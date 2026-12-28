#include "NetworkDemoGame.h"
#include "Actor.h"
#include "BaseScene.h"
#include "Input.h"
#include "Logger.h"
#include "NetworkCharacterComponent.h"
#include "NetworkManager.h"
#include "NetworkObjectComponent.h"
#include "SceneManager.h"
#include "UILayout.h"
#include "UILayoutComponent.h"

#ifdef USE_EOS
#include "Source/Eos/EosTransport.h"
#endif

#include <Windows.h>

#include <any>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <cwchar>
#include <format>
#include <optional>
#include <string>
#include <utility>

namespace {
    using Clock = std::chrono::steady_clock;

    constexpr const char* kSceneName     = "NetworkDemo";
    constexpr int64_t     kCycleMs       = 5000;  // 自動操作の 1 回り
    constexpr int64_t     kWalkMs        = 3000;  // そのうち、歩いている時間
    constexpr int64_t     kLogMs         = 4800;  // 止まってから、位置がそろうのを待ってログに出す時刻
    constexpr float       kSpawnSpacing  = 3.0f;
    constexpr uint32_t    kSpawnColumns  = 4;
    constexpr float       kBadLatencyMs  = 50.0f;
    constexpr float       kBadLossRate   = 0.05f;
    constexpr Tako::Vector4 kColors[]    = { { 0.9f, 0.3f, 0.3f, 1.0f }, { 0.3f, 0.5f, 0.95f, 1.0f }, { 0.35f, 0.85f, 0.4f, 1.0f }, { 0.95f, 0.8f, 0.25f, 1.0f } };

    const Clock::time_point startTime = Clock::now();

    std::optional<double> FindArgument(const wchar_t* name)
    {
        const wchar_t* found = std::wcsstr(GetCommandLineW(), name);
        return found ? std::optional(std::wcstod(found + std::wcslen(name), nullptr)) : std::nullopt;
    }

    bool isAutopilot = std::wcsstr(GetCommandLineW(), L"--autopilot") != nullptr;

    // 1 回だけ行う予約
    std::optional<double> reloadAt = FindArgument(L"--reload-at=");
    std::optional<double> quitAt   = FindArgument(L"--quit-at=");

#ifdef USE_EOS
    /// <returns>引数の値。引数はあるが値が無ければ空の文字列</returns>
    std::optional<std::string> FindText(const wchar_t* name)
    {
        const wchar_t* found = std::wcsstr(GetCommandLineW(), name);
        if (!found) {
            return std::nullopt;
        }
        std::string text;
        for (found += std::wcslen(name); *found && *found != L' ' && *found != L'"'; ++found) {
            if (*found != L'=') {
                text += static_cast<char>(*found);
            }
        }
        return text;
    }

    std::optional<std::string> roomToHost = FindText(L"--room");
    std::optional<std::string> roomToJoin = FindText(L"--join-room");

    void CopyToClipboard(const std::string& text)
    {
        if (!OpenClipboard(nullptr)) {
            return;
        }
        EmptyClipboard();
        const HGLOBAL memory = GlobalAlloc(GMEM_MOVEABLE, text.size() + 1);
        if (void* const bytes = memory ? GlobalLock(memory) : nullptr) {
            std::memcpy(bytes, text.c_str(), text.size() + 1);
            GlobalUnlock(memory);
            SetClipboardData(CF_TEXT, memory);
        }
        CloseClipboard();
    }

    std::string PasteFromClipboard()
    {
        std::string text;
        if (!OpenClipboard(nullptr)) {
            return text;
        }
        const HANDLE memory = GetClipboardData(CF_TEXT);
        if (const void* const bytes = memory ? GlobalLock(memory) : nullptr) {
            text = static_cast<const char*>(bytes);
            GlobalUnlock(memory);
        }
        CloseClipboard();
        return text;
    }
#endif

    int64_t WallClockMs()
    {
        return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::system_clock::now().time_since_epoch()).count();
    }

    bool IsDue(std::optional<double>& at)
    {
        if (!at || std::chrono::duration<double>(Clock::now() - startTime).count() < *at) {
            return false;
        }
        at.reset();
        return true;
    }
}

bool NetworkDemoGame::IsAutopilot() {
    return isAutopilot;
}

NetworkPlayerInput NetworkDemoGame::MakeAutopilotInput() {
    const int64_t      time = WallClockMs() % kCycleMs;
    NetworkPlayerInput input;
    if (time < kWalkMs) {
        const float angle = static_cast<float>(time) / static_cast<float>(kWalkMs) * 6.2831853f;
        input.move        = { std::cos(angle), std::sin(angle) };
        input.jump        = time % 1000 < 100;
    }
    return input;
}

void NetworkDemoGame::Awake() {
    if (const std::optional<double> maxPlayers = FindArgument(L"--max-players=")) {
        Tako::NetworkManager::GetInstance()->SetMaxPlayers(static_cast<uint32_t>(*maxPlayers));
    }
    const std::optional<double> latency = FindArgument(L"--latency=");
    const std::optional<double> loss    = FindArgument(L"--loss=");
    if (latency || loss) {
        Tako::NetworkManager::GetInstance()->SetSimulatedConditions(static_cast<float>(latency.value_or(0.0)), static_cast<float>(loss.value_or(0.0) * 0.01));
    }
}

void NetworkDemoGame::BeginPlay() {
    Tako::NetworkManager* network = Tako::NetworkManager::GetInstance();
    Subscribe(Tako::NetworkManager::kDisconnectedEvent, [](const std::any&) { Tako::SceneManager::GetInstance()->ChangeScene(kSceneName); });
#ifdef USE_EOS
    if (const auto room = std::exchange(roomToHost, std::nullopt)) {
        network->StartHost(EosTransport::Host(network->GetMaxPlayers(), *room));
    }
    if (const auto room = std::exchange(roomToJoin, std::nullopt)) {
        network->StartClient(EosTransport::Join(*room));
    }
#endif
    if (!network->HasAuthority()) {
        return;
    }
    for (Tako::ClientId client : network->GetClientIds()) {
        SpawnPlayer(client);
    }
    Subscribe(Tako::NetworkManager::kClientConnectedEvent, [this](const std::any& client) { SpawnPlayer(std::any_cast<Tako::ClientId>(client)); });
}

void NetworkDemoGame::Tick(float) {
    const Tako::Input*    input   = Tako::Input::GetInstance();
    Tako::NetworkManager* network = Tako::NetworkManager::GetInstance();
    Tako::SceneManager*   scenes  = Tako::SceneManager::GetInstance();
    if (input->TriggerKey(DIK_H)) {
        network->StartHost();
    }
    if (input->TriggerKey(DIK_J)) {
        network->StartClient("127.0.0.1");
    }
#ifdef USE_EOS
    if (input->TriggerKey(DIK_R)) {
        network->StartHost(EosTransport::Host(network->GetMaxPlayers()));
    }
    if (input->TriggerKey(DIK_C) && !network->GetRoomCode().empty()) {
        CopyToClipboard(network->GetRoomCode());
    }
    if (input->TriggerKey(DIK_T)) {
        network->StartClient(EosTransport::Join(PasteFromClipboard()));
    }
#endif
    if (input->TriggerKey(DIK_K) && !network->IsOffline()) {
        network->Shutdown();
        scenes->ChangeScene(kSceneName);
    }
    if (input->TriggerKey(DIK_N) || (network->IsServer() && IsDue(reloadAt))) {
        scenes->ChangeScene(kSceneName);
    }
    if (input->TriggerKey(DIK_L)) {
        const bool isBad = network->GetSimulatedLatencyMs() > 0.0f;
        network->SetSimulatedConditions(isBad ? 0.0f : kBadLatencyMs, isBad ? 0.0f : kBadLossRate);
    }
    if (input->TriggerKey(DIK_P)) {
        isAutopilot = !isAutopilot;
    }
    if (IsDue(quitAt)) {
        PostQuitMessage(0);
    }

    const std::string status = MakeStatus();
    const Tako::Actor* hud   = GetOwner()->Resolve(hud_);
    if (auto* ui = hud ? hud->GetComponent<Tako::UILayoutComponent>() : nullptr) {
        ui->GetLayout().SetText("Status", status);
    }
    const int64_t cycle = (WallClockMs() - kLogMs) / kCycleMs;
    if (isAutopilot && cycle != loggedCycle_) {
        loggedCycle_ = cycle;
        Tako::Logger::Log("[NetDemo %lld] %s\n", cycle % 100000, status.c_str());
    }
}

void NetworkDemoGame::SpawnPlayer(uint32_t client) {
    Tako::Actor* player = GetOwner()->GetScene()->Spawn("NetworkPlayer");
    if (!player) {
        return;
    }
    const float column = static_cast<float>(client % kSpawnColumns) - (kSpawnColumns - 1) * 0.5f;
    player->GetTransform().translate = { column * kSpawnSpacing, 1.5f, 0.0f };
    player->GetComponent<Tako::NetworkObjectComponent>()->SetOwnerClientId(client);
    player->GetScript<NetworkPlayer>()->SetColor(kColors[client % std::size(kColors)]);
}

std::string NetworkDemoGame::MakeStatus() const {
    static constexpr const char*              kModes[]    = { "Offline", "Server", "Host", "Client" };
    const Tako::NetworkManager*               network     = Tako::NetworkManager::GetInstance();
    const Tako::NetworkManager::Traffic       traffic     = network->GetTraffic();
    float                                     roundTripMs = 0.0f;
    for (const Tako::NetworkManager::ClientInfo& connection : network->GetConnections()) {
        roundTripMs = (std::max)(roundTripMs, connection.roundTripMs);
    }
    const std::string roomCode = network->GetRoomCode();
    std::string text = std::format("{}{} (ID {})  objects {}  RTT {:.0f} ms  sent {:.1f} / received {:.1f} KB/s\n", roomCode.empty() ? "" : "Room " + roomCode + "  ", kModes[static_cast<size_t>(network->GetMode())],
        network->GetLocalClientId(), network->GetObjectCount(), roundTripMs, static_cast<float>(traffic.sentBytes) / 1024.0f, static_cast<float>(traffic.receivedBytes) / 1024.0f);
    for (const std::unique_ptr<Tako::Actor>& actor : GetOwner()->GetScene()->GetActors()) {
        const auto* object = actor->GetComponent<Tako::NetworkObjectComponent>();
        if (!object) {
            continue;
        }
        const Tako::Vector3 position = actor->GetWorldPosition();
        text += std::format("[{} {} owner {} ({:.2f}, {:.2f}, {:.2f})", actor->GetName(), actor->GetId(), object->GetOwnerClientId(), position.x, position.y, position.z);
        if (const auto* player = actor->GetScript<NetworkPlayer>()) {
            text += std::format(" score {} fixed {}", player->GetScore(), actor->GetComponent<Tako::NetworkCharacterComponent>()->GetCorrectionCount());
        }
        text += "] ";
    }
    return text;
}
