#include "EosTransport.h"
#include "EosConfig.h"
#include "EosSecret.h"
#include "Logger.h"

#include <Windows.h>
#include <eos_sdk.h>
#include <eos_connect.h>
#include <eos_lobby.h>
#include <eos_logging.h>
#include <eos_p2p.h>

#include <algorithm>
#include <cctype>
#include <cwchar>
#include <filesystem>
#include <format>
#include <iterator>
#include <random>
#include <string_view>
#include <thread>
#include <utility>

// DLL は LoadSdk が読むので、起動のときには要らない
#pragma comment(lib, "EOSSDK-Win64-Shipping.lib")
#pragma comment(lib, "delayimp.lib")

namespace {
    using namespace std::chrono_literals;

    constexpr const wchar_t* kDllName       = L"EOSSDK-Win64-Shipping.dll";
    constexpr const wchar_t* kEditorDllPath = L"../ThirdParty/EOS/Bin/EOSSDK-Win64-Shipping.dll";  // エディタの作業フォルダー（GameProject）から
    constexpr const char*    kSocketPrefix  = "Tako-";
    constexpr const char*    kBucketId      = "TakoRoom";
    constexpr const char*    kDeviceModel   = "PC Windows";
    constexpr const char*    kDisplayName   = "Player";  // 本名などが入りうる Windows のユーザー名は送らない

    constexpr std::string_view kCodeCharacters = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";  // 見間違えやすい I・L・O・0・1 は使わない
    constexpr size_t           kCodeLength     = 6;
    constexpr size_t           kMinCodeLength  = EOS_LOBBY_MIN_LOBBYIDOVERRIDE_LENGTH;
    constexpr size_t           kMaxCodeLength  = 20;  // 接続の名前（32 文字まで）に入る長さ

    constexpr uint32_t kSpareMembers   = 4;     // 満員を知らせてから切れるよう、遊べる人数より多く入れる
    constexpr double   kConnectTimeout = 40.0;  // ログイン・部屋・中継への切り替えを含む（秒）
    constexpr auto     kCloseDelay     = 1000ms;
    constexpr auto     kLeaveTimeout   = 1000ms;
    constexpr auto     kLeaveInterval  = 5ms;

    enum Channel : uint8_t {
        kReliableChannel,
        kUnreliableChannel,
    };

    bool HasArgument(const wchar_t* name)
    {
        return std::wcsstr(GetCommandLineW(), name) != nullptr;
    }

    std::string MakeRandomCode()
    {
        std::random_device                    random;
        std::uniform_int_distribution<size_t> pick(0, kCodeCharacters.size() - 1);
        std::string                           code;
        std::generate_n(std::back_inserter(code), kCodeLength, [&] { return kCodeCharacters[pick(random)]; });
        return code;
    }

    /// <returns>英数字だけを大文字にした部屋番号。長さが合わなければ空</returns>
    std::string NormalizeRoomCode(const std::string& text)
    {
        std::string code;
        for (const unsigned char character : text) {
            if (std::isspace(character)) {
                continue;
            }
            if (character >= 0x80 || !std::isalnum(character)) {
                return {};
            }
            code += static_cast<char>(std::toupper(character));
        }
        return code.size() >= kMinCodeLength && code.size() <= kMaxCodeLength ? code : std::string();
    }

    /// <summary>
    /// SDK の DLL を読む。エディタは Game.dll を別のフォルダーへ写して使い、隣の DLL を見つけられないので、場所を指定する
    /// </summary>
    bool LoadSdk()
    {
        // SDK のスレッドが動き続けるので、外さない
        static const HMODULE library = [] {
            const HMODULE beside = LoadLibraryW(kDllName);
            return beside ? beside : LoadLibraryW(std::filesystem::absolute(kEditorDllPath).c_str());
        }();
        return library != nullptr;
    }

    EOS_P2P_SocketId MakeSocketId(const std::string& name)
    {
        EOS_P2P_SocketId socket{ .ApiVersion = EOS_P2P_SOCKETID_API_LATEST };
        name.copy(socket.SocketName, sizeof(socket.SocketName) - 1);
        return socket;
    }

    EosTransport* ToTransport(void* clientData)
    {
        return static_cast<EosTransport*>(clientData);
    }
}

EosTransport::EosTransport(uint32_t maxPlayers, const std::string& roomCode) : maxPlayers_(maxPlayers), roomCode_(roomCode), receiveBuffer_(EOS_P2P_MAX_PACKET_SIZE) {}

EosTransport::~EosTransport() {
    if (!platform_) {
        return;
    }
    bool isDone = false;
    if (user_) {
        LeaveRoom(isDone);
    }
    // 途中だった処理の知らせが、この中で来ることがある。platform_ が無ければ、続きの処理へ進まない
    EOS_Platform_Release(std::exchange(platform_, nullptr));
    // SDK は残るので、外さないと、Game.dll が外れた後にも呼ばれる
    EOS_Logging_SetCallback(nullptr);
}

std::unique_ptr<EosTransport> EosTransport::Host(uint32_t maxPlayers, const std::string& roomCode) {
    std::unique_ptr<EosTransport> transport(new EosTransport((std::max)(maxPlayers, 1u), roomCode.empty() ? MakeRandomCode() : NormalizeRoomCode(roomCode)));
    transport->isCodeFixed_ = !roomCode.empty();
    return transport;
}

std::unique_ptr<EosTransport> EosTransport::Join(const std::string& roomCode) {
    return std::unique_ptr<EosTransport>(new EosTransport(0, NormalizeRoomCode(roomCode)));
}

void EosTransport::Poll(std::vector<Event>& events) {
    if (!isStarted_) {
        isStarted_ = true;
        Start();
    }
    if (platform_) {
        EOS_Platform_Tick(platform_);
    }
    if (user_) {
        ReceivePackets();
        ClosePeersOnTime();
    }
    std::ranges::move(events_, std::back_inserter(events));
    events_.clear();
}

void EosTransport::Send(PeerId peer, std::span<const uint8_t> data, bool isReliable) {
    const auto found = std::ranges::find(peers_, peer, &Peer::id);
    if (found == peers_.end()) {
        return;
    }
    const EOS_P2P_SocketId          socket = MakeSocketId(found->socketName);
    const EOS_P2P_SendPacketOptions options{
        .ApiVersion                   = EOS_P2P_SENDPACKET_API_LATEST,
        .LocalUserId                  = user_,
        .RemoteUserId                 = found->user,
        .SocketId                     = &socket,
        .Channel                      = static_cast<uint8_t>(isReliable ? kReliableChannel : kUnreliableChannel),
        .DataLengthBytes              = static_cast<uint32_t>(data.size()),
        .Data                         = data.data(),
        .bAllowDelayedDelivery        = isReliable,
        .Reliability                  = isReliable ? EOS_EPacketReliability::EOS_PR_ReliableOrdered : EOS_EPacketReliability::EOS_PR_UnreliableUnordered,
        .bDisableAutoAcceptConnection = EOS_TRUE,
    };
    const EOS_EResult result = EOS_P2P_SendPacket(EOS_Platform_GetP2PInterface(platform_), &options);
    if (isReliable && result != EOS_EResult::EOS_Success) {
        // 必ず届く物が 1 つでも欠けると、続きを読めない
        Tako::Logger::Log("EosTransport: a packet could not be sent (%s), so the connection was closed\n", EOS_EResult_ToString(result));
        Close(found->user, found->socketName);
    }
}

void EosTransport::Disconnect(PeerId peer) {
    // 切ると送りかけの物が捨てられる。届いたかは分からないので、少し待ってから切る
    if (const auto found = std::ranges::find(peers_, peer, &Peer::id); found != peers_.end() && !found->closeAt) {
        found->closeAt = Clock::now() + kCloseDelay;
    }
}

std::string EosTransport::GetRoomCode() const {
    return isInRoom_ ? roomCode_ : std::string();
}

double EosTransport::GetConnectTimeout() const {
    return kConnectTimeout;
}

void EosTransport::Start() {
    if (roomCode_.empty()) {
        Fail("read the room code", "letters and digits only, 4 to 20 characters");
        return;
    }
    if (!LoadSdk()) {
        Fail("load the EOS SDK", "EOSSDK-Win64-Shipping.dll was not found");
        return;
    }
    const EOS_InitializeOptions initialize{
        .ApiVersion     = EOS_INITIALIZE_API_LATEST,
        .ProductName    = kEosProductName,
        .ProductVersion = "1.0",
    };
    // 2 回目からは EOS_AlreadyConfigured。EOS_Shutdown の後は使い直せないので、呼ばない
    const EOS_EResult result = EOS_Initialize(&initialize);
    if (result != EOS_EResult::EOS_Success && result != EOS_EResult::EOS_AlreadyConfigured) {
        Fail("initialize", EOS_EResult_ToString(result));
        return;
    }
    // SDK のスレッドからも呼ばれうるので、1 つのスレッドから使う Logger は通さない
    EOS_Logging_SetCallback([](const EOS_LogMessage* message) { OutputDebugStringA(std::format("{}: {}\n", message->Category, message->Message).c_str()); });
    EOS_Logging_SetLogLevel(EOS_ELogCategory::EOS_LC_ALL_CATEGORIES, EOS_ELogLevel::EOS_LOG_Warning);
    if (HasArgument(L"--eos-log")) {
        EOS_Logging_SetLogLevel(EOS_ELogCategory::EOS_LC_P2P, EOS_ELogLevel::EOS_LOG_VeryVerbose);
    }

    const EOS_Platform_Options options{
        .ApiVersion        = EOS_PLATFORM_OPTIONS_API_LATEST,
        .ProductId         = kEosProductId,
        .SandboxId         = kEosSandboxId,
        .ClientCredentials = { kEosClientId, kEosClientSecret },
        .DeploymentId      = kEosDeploymentId,
        .Flags             = EOS_PF_DISABLE_OVERLAY,
    };
    platform_ = EOS_Platform_Create(&options);
    if (!platform_) {
        EOS_Logging_SetCallback(nullptr);
        Fail("create the platform", "check the IDs in EosConfig.h and EosSecret.h");
        return;
    }
    if (HasArgument(L"--eos-relay")) {
        const EOS_P2P_SetRelayControlOptions relay{ .ApiVersion = EOS_P2P_SETRELAYCONTROL_API_LATEST, .RelayControl = EOS_ERelayControl::EOS_RC_ForceRelays };
        EOS_P2P_SetRelayControl(EOS_Platform_GetP2PInterface(platform_), &relay);
    }
    const EOS_Connect_AddNotifyAuthExpirationOptions expiration{ .ApiVersion = EOS_CONNECT_ADDNOTIFYAUTHEXPIRATION_API_LATEST };
    EOS_Connect_AddNotifyAuthExpiration(EOS_Platform_GetConnectInterface(platform_), &expiration, this, [](const EOS_Connect_AuthExpirationCallbackInfo* data) { ToTransport(data->ClientData)->Login(); });

    if (!HasArgument(L"--eos-new-user")) {
        CreateDeviceId();
        return;
    }
    const EOS_Connect_DeleteDeviceIdOptions deletion{ .ApiVersion = EOS_CONNECT_DELETEDEVICEID_API_LATEST };
    EOS_Connect_DeleteDeviceId(EOS_Platform_GetConnectInterface(platform_), &deletion, this,
        [](const EOS_Connect_DeleteDeviceIdCallbackInfo* data) { ToTransport(data->ClientData)->CreateDeviceId(); });
}

void EosTransport::CreateDeviceId() {
    if (!platform_) {
        return;
    }
    const EOS_Connect_CreateDeviceIdOptions options{ .ApiVersion = EOS_CONNECT_CREATEDEVICEID_API_LATEST, .DeviceModel = kDeviceModel };
    EOS_Connect_CreateDeviceId(EOS_Platform_GetConnectInterface(platform_), &options, this, [](const EOS_Connect_CreateDeviceIdCallbackInfo* data) {
        EosTransport* self = ToTransport(data->ClientData);
        if (data->ResultCode == EOS_EResult::EOS_Success || data->ResultCode == EOS_EResult::EOS_DuplicateNotAllowed) {
            self->Login();
        } else if (EOS_EResult_IsOperationComplete(data->ResultCode)) {
            self->Fail("create a device ID", EOS_EResult_ToString(data->ResultCode));
        }
    });
}

void EosTransport::Login() {
    if (!platform_) {
        return;
    }
    const EOS_Connect_Credentials   credentials{ .ApiVersion = EOS_CONNECT_CREDENTIALS_API_LATEST, .Type = EOS_EExternalCredentialType::EOS_ECT_DEVICEID_ACCESS_TOKEN };
    const EOS_Connect_UserLoginInfo info{ .ApiVersion = EOS_CONNECT_USERLOGININFO_API_LATEST, .DisplayName = kDisplayName };
    const EOS_Connect_LoginOptions  options{ .ApiVersion = EOS_CONNECT_LOGIN_API_LATEST, .Credentials = &credentials, .UserLoginInfo = &info };
    EOS_Connect_Login(EOS_Platform_GetConnectInterface(platform_), &options, this, [](const EOS_Connect_LoginCallbackInfo* data) {
        EosTransport* self = ToTransport(data->ClientData);
        if (!self->platform_) {
            return;
        }
        if (data->ResultCode == EOS_EResult::EOS_Success) {
            self->OnLoggedIn(data->LocalUserId);
        } else if (data->ResultCode == EOS_EResult::EOS_InvalidUser && data->ContinuanceToken) {
            // 初めての人
            const EOS_Connect_CreateUserOptions creation{ .ApiVersion = EOS_CONNECT_CREATEUSER_API_LATEST, .ContinuanceToken = data->ContinuanceToken };
            EOS_Connect_CreateUser(EOS_Platform_GetConnectInterface(self->platform_), &creation, self, [](const EOS_Connect_CreateUserCallbackInfo* created) {
                if (created->ResultCode == EOS_EResult::EOS_Success) {
                    ToTransport(created->ClientData)->OnLoggedIn(created->LocalUserId);
                } else if (EOS_EResult_IsOperationComplete(created->ResultCode)) {
                    ToTransport(created->ClientData)->Fail("create a user", EOS_EResult_ToString(created->ResultCode));
                }
            });
        } else if (self->user_) {
            // 期限を延ばせなかっただけなので、今の接続は続ける
            Tako::Logger::Log("EosTransport: failed to renew the login (%s)\n", EOS_EResult_ToString(data->ResultCode));
        } else if (EOS_EResult_IsOperationComplete(data->ResultCode)) {
            self->Fail("log in", EOS_EResult_ToString(data->ResultCode));
        }
    });
}

void EosTransport::OnLoggedIn(User user) {
    // 期限が切れる前のログインし直しでも、ここに来る
    if (user_ || !platform_) {
        return;
    }
    user_ = user;
    AddNotifications();
    if (IsHost()) {
        CreateRoom();
    } else {
        JoinRoom();
    }
}

void EosTransport::AddNotifications() {
    const EOS_HP2P p2p = EOS_Platform_GetP2PInterface(platform_);
    if (IsHost()) {
        const EOS_P2P_AddNotifyPeerConnectionRequestOptions request{ .ApiVersion = EOS_P2P_ADDNOTIFYPEERCONNECTIONREQUEST_API_LATEST, .LocalUserId = user_ };
        EOS_P2P_AddNotifyPeerConnectionRequest(p2p, &request, this, [](const EOS_P2P_OnIncomingConnectionRequestInfo* data) {
            EosTransport* self = ToTransport(data->ClientData);
            if (self->isInRoom_ && std::string_view(data->SocketId->SocketName).starts_with(self->socketPrefix_)) {
                self->Accept(data->RemoteUserId, data->SocketId->SocketName);
            }
        });
    }
    const EOS_P2P_AddNotifyPeerConnectionEstablishedOptions established{ .ApiVersion = EOS_P2P_ADDNOTIFYPEERCONNECTIONESTABLISHED_API_LATEST, .LocalUserId = user_ };
    EOS_P2P_AddNotifyPeerConnectionEstablished(p2p, &established, this, [](const EOS_P2P_OnPeerConnectionEstablishedInfo* data) {
        Tako::Logger::Log("EosTransport: %s (%s)\n", data->ConnectionType == EOS_EConnectionEstablishedType::EOS_CET_Reconnection ? "reconnected" : "connected",
            data->NetworkType == EOS_ENetworkConnectionType::EOS_NCT_RelayedConnection ? "through a relay" : "directly");
        EosTransport* self = ToTransport(data->ClientData);
        if (Peer* peer = self->FindPeer(data->RemoteUserId, data->SocketId->SocketName)) {
            self->OnConnected(*peer);
        }
    });
    const EOS_P2P_AddNotifyPeerConnectionClosedOptions closed{ .ApiVersion = EOS_P2P_ADDNOTIFYPEERCONNECTIONCLOSED_API_LATEST, .LocalUserId = user_ };
    EOS_P2P_AddNotifyPeerConnectionClosed(p2p, &closed, this, [](const EOS_P2P_OnRemoteConnectionClosedInfo* data) {
        EosTransport* self = ToTransport(data->ClientData);
        const Peer*   peer = self->FindPeer(data->RemoteUserId, data->SocketId->SocketName);
        if (!peer) {
            return;
        }
        if (peer->id == 0 && !self->IsHost()) {
            self->Fail("connect to the host", "the host did not answer");
        }
        self->Close(peer->user, peer->socketName);
    });
}

void EosTransport::CreateRoom() {
    socketPrefix_ = kSocketPrefix + roomCode_ + '-';
    const EOS_Lobby_CreateLobbyOptions options{
        .ApiVersion            = EOS_LOBBY_CREATELOBBY_API_LATEST,
        .LocalUserId           = user_,
        .MaxLobbyMembers       = (std::min)(maxPlayers_ + kSpareMembers, static_cast<uint32_t>(EOS_LOBBY_MAX_LOBBY_MEMBERS)),
        .PermissionLevel       = EOS_ELobbyPermissionLevel::EOS_LPL_INVITEONLY,  // 番号を知らない人の検索に出さない
        .BucketId              = kBucketId,
        .bDisableHostMigration = EOS_TRUE,
        .LobbyId               = roomCode_.c_str(),
        .bEnableJoinById       = EOS_TRUE,
    };
    EOS_Lobby_CreateLobby(EOS_Platform_GetLobbyInterface(platform_), &options, this, [](const EOS_Lobby_CreateLobbyCallbackInfo* data) {
        EosTransport* self = ToTransport(data->ClientData);
        if (data->ResultCode == EOS_EResult::EOS_Success) {
            self->isInRoom_ = true;
            Tako::Logger::Log("EosTransport: created the room %s\n", self->roomCode_.c_str());
        } else if (data->ResultCode == EOS_EResult::EOS_Lobby_LobbyAlreadyExists && !self->isCodeFixed_) {
            self->roomCode_ = MakeRandomCode();
            self->CreateRoom();
        } else if (EOS_EResult_IsOperationComplete(data->ResultCode)) {
            self->Fail("create the room", EOS_EResult_ToString(data->ResultCode));
        }
    });
}

void EosTransport::JoinRoom() {
    socketPrefix_ = kSocketPrefix + roomCode_ + '-';
    const EOS_Lobby_JoinLobbyByIdOptions options{ .ApiVersion = EOS_LOBBY_JOINLOBBYBYID_API_LATEST, .LobbyId = roomCode_.c_str(), .LocalUserId = user_ };
    EOS_Lobby_JoinLobbyById(EOS_Platform_GetLobbyInterface(platform_), &options, this, [](const EOS_Lobby_JoinLobbyByIdCallbackInfo* data) {
        EosTransport* self = ToTransport(data->ClientData);
        if (data->ResultCode == EOS_EResult::EOS_Success) {
            self->isInRoom_ = true;
            self->ConnectToHost();
        } else if (EOS_EResult_IsOperationComplete(data->ResultCode)) {
            self->Fail("join the room", EOS_EResult_ToString(data->ResultCode));
        }
    });
}

void EosTransport::ConnectToHost() {
    if (!platform_) {
        return;
    }
    const EOS_Lobby_CopyLobbyDetailsHandleOptions copy{ .ApiVersion = EOS_LOBBY_COPYLOBBYDETAILSHANDLE_API_LATEST, .LobbyId = roomCode_.c_str(), .LocalUserId = user_ };
    EOS_HLobbyDetails                             details = nullptr;
    const EOS_EResult                             result  = EOS_Lobby_CopyLobbyDetailsHandle(EOS_Platform_GetLobbyInterface(platform_), &copy, &details);
    if (result != EOS_EResult::EOS_Success) {
        Fail("read the room", EOS_EResult_ToString(result));
        return;
    }
    const EOS_LobbyDetails_GetLobbyOwnerOptions options{ .ApiVersion = EOS_LOBBYDETAILS_GETLOBBYOWNER_API_LATEST };
    const User                                  host = EOS_LobbyDetails_GetLobbyOwner(details, &options);
    EOS_LobbyDetails_Release(details);
    if (!host || host == user_) {
        Fail("connect to the host", "the room belongs to this PC (use --eos-new-user to test on one PC)");
        return;
    }
    // 名前が前と同じだと、EOS が前の接続の続きとして扱い、ホストが入り直しに気付けない
    Accept(host, socketPrefix_ + MakeRandomCode());
}

void EosTransport::ReceivePackets() {
    const EOS_HP2P                      p2p = EOS_Platform_GetP2PInterface(platform_);
    const EOS_P2P_ReceivePacketOptions options{
        .ApiVersion       = EOS_P2P_RECEIVEPACKET_API_LATEST,
        .LocalUserId      = user_,
        .MaxDataSizeBytes = static_cast<uint32_t>(receiveBuffer_.size()),
    };
    User             sender  = nullptr;
    EOS_P2P_SocketId socket  = {};
    uint8_t          channel = 0;
    uint32_t         size    = 0;
    while (EOS_P2P_ReceivePacket(p2p, &options, &sender, &socket, &channel, receiveBuffer_.data(), &size) == EOS_EResult::EOS_Success) {
        if (Peer* peer = FindPeer(sender, socket.SocketName)) {
            // 最初のパケットが、つながった知らせより先に届くことがある
            OnConnected(*peer);
            events_.push_back({ EventType::Received, peer->id, channel == kReliableChannel, std::vector<uint8_t>(receiveBuffer_.begin(), receiveBuffer_.begin() + size) });
        }
    }
}

void EosTransport::ClosePeersOnTime() {
    const Clock::time_point now = Clock::now();
    for (const Peer& peer : std::vector<Peer>(peers_)) {
        if (peer.closeAt && *peer.closeAt <= now) {
            Close(peer.user, peer.socketName);
        }
    }
}

void EosTransport::LeaveRoom(bool& isDone) {
    while (!peers_.empty()) {
        Close(peers_.back().user, peers_.back().socketName);
    }
    if (!isInRoom_) {
        return;
    }
    const EOS_HLobby lobby = EOS_Platform_GetLobbyInterface(platform_);
    if (IsHost()) {
        const EOS_Lobby_DestroyLobbyOptions options{ .ApiVersion = EOS_LOBBY_DESTROYLOBBY_API_LATEST, .LocalUserId = user_, .LobbyId = roomCode_.c_str() };
        EOS_Lobby_DestroyLobby(lobby, &options, &isDone, [](const EOS_Lobby_DestroyLobbyCallbackInfo* data) { *static_cast<bool*>(data->ClientData) = true; });
    } else {
        const EOS_Lobby_LeaveLobbyOptions options{ .ApiVersion = EOS_LOBBY_LEAVELOBBY_API_LATEST, .LocalUserId = user_, .LobbyId = roomCode_.c_str() };
        EOS_Lobby_LeaveLobby(lobby, &options, &isDone, [](const EOS_Lobby_LeaveLobbyCallbackInfo* data) { *static_cast<bool*>(data->ClientData) = true; });
    }
    // ponytail: 抜けるときに画面が一瞬止まる。気になるなら、別のスレッドか次のフレームへ回す
    const Clock::time_point limit = Clock::now() + kLeaveTimeout;
    while (!isDone && Clock::now() < limit) {
        EOS_Platform_Tick(platform_);
        std::this_thread::sleep_for(kLeaveInterval);
    }
}

void EosTransport::Accept(User user, const std::string& socketName) {
    if (FindPeer(user, socketName)) {
        return;
    }
    // 落ちた人が入り直した。前の接続だけを閉じて受けると、SDK が前の状態を引き継ぎ、届いたパケットを捨て続ける。
    // 新しい申し込みも閉じて、その人の状態を SDK から消してから、こちらから同じ名前でつなぐ
    if (const auto previous = std::ranges::find(peers_, user, &Peer::user); previous != peers_.end()) {
        Close(user, previous->socketName);
        Close(user, socketName);
    }
    peers_.push_back({ 0, user, socketName, std::nullopt });
    const EOS_P2P_SocketId                socket = MakeSocketId(socketName);
    const EOS_P2P_AcceptConnectionOptions options{ .ApiVersion = EOS_P2P_ACCEPTCONNECTION_API_LATEST, .LocalUserId = user_, .RemoteUserId = user, .SocketId = &socket };
    EOS_P2P_AcceptConnection(EOS_Platform_GetP2PInterface(platform_), &options);
}

void EosTransport::OnConnected(Peer& peer) {
    if (peer.id == 0) {
        peer.id = nextPeerId_++;
        events_.push_back({ EventType::Connected, peer.id, true, {} });
    }
}

void EosTransport::Close(User user, std::string socketName) {
    const EOS_P2P_SocketId               socket = MakeSocketId(socketName);
    const EOS_P2P_CloseConnectionOptions options{ .ApiVersion = EOS_P2P_CLOSECONNECTION_API_LATEST, .LocalUserId = user_, .RemoteUserId = user, .SocketId = &socket };
    EOS_P2P_CloseConnection(EOS_Platform_GetP2PInterface(platform_), &options);

    const Peer* peer = FindPeer(user, socketName);
    if (!peer) {
        return;
    }
    if (peer->id != 0) {
        events_.push_back({ EventType::Disconnected, peer->id, true, {} });
    }
    peers_.erase(peers_.begin() + (peer - peers_.data()));
}

EosTransport::Peer* EosTransport::FindPeer(User user, std::string_view socketName) {
    const auto found = std::ranges::find_if(peers_, [&](const Peer& peer) { return peer.user == user && peer.socketName == socketName; });
    return found != peers_.end() ? &*found : nullptr;
}

void EosTransport::Fail(const char* step, const char* reason) {
    Tako::Logger::Log("EosTransport: failed to %s (%s)\n", step, reason);
    events_.push_back({ EventType::Failed, 0, true, {} });
}
