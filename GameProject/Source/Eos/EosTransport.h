#pragma once
#include "NetworkTransport.h"

#include <chrono>
#include <cstdint>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

struct EOS_PlatformHandle;
struct EOS_ProductUserIdDetails;

/// <summary>
/// Epic Online Services（EOS）の部屋でつなぐ通信路。IP アドレスもポート開放も要らず、直接つながらない家どうしは Epic の中継を通る。
/// 遊ぶ人の登録は要らない（Windows のユーザーごとに、EOS が番号を付ける）。
/// 開発用の起動の引数：--eos-new-user（番号を作り直す。同じ PC で 2 人分を試すとき、後から起動する方に付ける）、
/// --eos-relay（直接つながず、いつも中継を通る）、--eos-log（つながらない原因を調べる、SDK の細かいログ。IP アドレスも出る）
/// </summary>
class EosTransport final : public Tako::NetworkTransport {
public: //メンバー関数
    ~EosTransport() override;
    EosTransport(const EosTransport&) = delete;
    EosTransport& operator=(const EosTransport&) = delete;

    /// <summary>
    /// 部屋を作る。できると、GetRoomCode が部屋番号を返す
    /// </summary>
    /// <param name="maxPlayers">ホストも数えた、遊べる人数</param>
    /// <param name="roomCode">部屋番号。空なら自動で決める</param>
    static std::unique_ptr<EosTransport> Host(uint32_t maxPlayers, const std::string& roomCode = {});

    /// <summary>
    /// 部屋に入る。結果は Poll が Connected か Failed で返す
    /// </summary>
    /// <param name="roomCode">部屋番号。大文字と小文字、前後の空白は区別しない</param>
    static std::unique_ptr<EosTransport> Join(const std::string& roomCode);

    void Poll(std::vector<Event>& events) override;

    void Send(PeerId peer, std::span<const uint8_t> data, bool isReliable) override;

    /// <summary>
    /// Send がすぐに送るので、何もしない
    /// </summary>
    void Flush() override {}

    void Disconnect(PeerId peer) override;

    //=====================================
    //Getter
    //=====================================
    std::string GetRoomCode() const override;

    double GetConnectTimeout() const override;

private: //構造体
    using Clock = std::chrono::steady_clock;
    using User  = EOS_ProductUserIdDetails*;

    struct Peer {
        PeerId                           id   = 0;        ///< つながるまで 0
        User                             user = nullptr;
        std::string                      socketName;
        std::optional<Clock::time_point> closeAt;         ///< この時刻に切る
    };

private: //非公開関数
    EosTransport(uint32_t maxPlayers, const std::string& roomCode);

    /// <summary>
    /// SDK を用意して、ログインを始める
    /// </summary>
    void Start();

    /// <summary>
    /// この PC の番号を作る。もうあれば、それを使う
    /// </summary>
    void CreateDeviceId();

    void Login();

    void OnLoggedIn(User user);

    /// <summary>
    /// 接続の申し込み・つながった・切れた、の知らせを受け取る
    /// </summary>
    void AddNotifications();

    void CreateRoom();

    void JoinRoom();

    /// <summary>
    /// 入った部屋の持ち主へ、つなぎ始める
    /// </summary>
    void ConnectToHost();

    void ReceivePackets();

    void ClosePeersOnTime();

    /// <summary>
    /// 部屋を出る（ホストなら消す）。Epic に届くまで、少し待つ
    /// </summary>
    /// <param name="isDone">届いたら true になる。間に合わなければ、EOS_Platform_Release の中で書かれることがある</param>
    void LeaveRoom(bool& isDone);

    /// <summary>
    /// つなぎ始める。同じ人の前の接続が残っていれば、終わらせる
    /// </summary>
    void Accept(User user, const std::string& socketName);

    void OnConnected(Peer& peer);

    /// <param name="socketName">閉じる相手の中の名前を渡せるよう、写しで受け取る</param>
    void Close(User user, std::string socketName);

    Peer* FindPeer(User user, std::string_view socketName);

    /// <summary>
    /// この通信路では、もうつなげないことを知らせる
    /// </summary>
    void Fail(const char* step, const char* reason);

    bool IsHost() const { return maxPlayers_ > 0; }

private: //メンバー変数
    uint32_t             maxPlayers_   = 0;        ///< 参加する側では 0
    std::string          roomCode_;
    std::string          socketPrefix_;            ///< 接続の名前の、部屋番号までの部分。知らない人からの申し込みを断るのに使う
    bool                 isCodeFixed_  = false;    ///< 部屋番号を指定された（使われていても、別の番号にしない）
    bool                 isStarted_    = false;
    bool                 isInRoom_     = false;
    EOS_PlatformHandle*  platform_     = nullptr;
    User                 user_         = nullptr;  ///< この PC
    std::vector<Peer>    peers_;
    PeerId               nextPeerId_   = 1;
    std::vector<Event>   events_;                  ///< 次の Poll で渡す
    std::vector<uint8_t> receiveBuffer_;
};
