#pragma once
#include "ActorRef.h"
#include "Script.h"
#include "Vector3.h"

/// <summary>
/// 決めた距離を進み、待ってから、始めの位置に戻って繰り返す（ときどき通る電車・流れる雲など）
/// </summary>
TCLASS()
class Shuttle : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "置いた位置から進む距離", Speed = 0.1)
    Tako::Vector3  distance_{};
    TPROPERTY(Edit, Tooltip = "進むのにかかる時間（秒）", ClampMin = 0.1, Speed = 0.1)
    float          travel_ = 10.0f;
    TPROPERTY(Edit, Tooltip = "着いてから、次に進み始めるまでの時間（秒）", ClampMin = 0, Speed = 0.1)
    float          wait_   = 0.0f;
    TPROPERTY(Edit, Tooltip = "始まりのずれ（0〜1 で、進む時間と待つ時間の合計）", Speed = 0.01)
    float          phase_  = 0.0f;
    TPROPERTY(Edit, Tooltip = "進んでいる間だけオンにする Actor（踏切の警報灯など。無ければ空のまま）")
    Tako::ActorRef signal_;

    Tako::Vector3 home_{};
    float         time_ = 0.0f;
};
