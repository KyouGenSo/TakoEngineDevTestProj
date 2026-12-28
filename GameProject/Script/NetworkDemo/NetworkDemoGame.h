#pragma once
#include "ActorRef.h"
#include "NetworkPlayer.h"
#include "Script.h"

#include <cstdint>
#include <string>

/// <summary>
/// NetworkDemo シーンの進行。プレイヤーを出し、H でホスト、J で参加、K で終わり、N でシーンの読み直し、L で悪い回線の再現、P で自動操作。
/// R で部屋を作り、C で部屋番号をコピーし、T でコピーした番号の部屋に入る（EOS。SDK があるときだけ）。
/// 起動の引数でも決められる：--room（--room=番号 で番号を指定）、--join-room=番号、--max-players=人数、--autopilot（自動操作と、1 秒ごとのログ）、--latency=ミリ秒、--loss=％、--reload-at=秒、--quit-at=秒
/// </summary>
TCLASS()
class NetworkDemoGame : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void Awake() override;

    void BeginPlay() override;

    void Tick(float deltaTime) override;

    /// <summary>
    /// 自動操作の入力。どの PC でも同じ時刻に、歩いて跳んで止まる（止まっている間に、位置がそろうかを見る）
    /// </summary>
    static NetworkPlayerInput MakeAutopilotInput();

    static bool IsAutopilot();

private: //非公開関数
    void SpawnPlayer(uint32_t client);

    std::string MakeStatus() const;

private: //メンバー変数
    TPROPERTY(Edit, Required, ActorWith = "UILayoutComponent", Tooltip = "Note と Status の要素に文字を書く")
    Tako::ActorRef hud_;

    int64_t loggedCycle_ = 0;
};
