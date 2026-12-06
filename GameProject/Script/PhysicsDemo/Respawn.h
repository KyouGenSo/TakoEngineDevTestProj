#pragma once
#include "Script.h"
#include "Transform.h"
#include "Vector3.h"

/// <summary>
/// Play を始めたときの位置と向きへ戻して、最初の速度を入れ直す。Interval 秒ごとと、R キーで戻す
/// </summary>
TCLASS()
class Respawn : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    void Reset();

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "この秒数ごとに戻す。0 なら、R キーのときだけ", ClampMin = 0, Speed = 0.1)
    float         interval_          = 0.0f;
    TPROPERTY(Edit, Tooltip = "戻したときに入れる速度（Rigidbody があるとき）", Speed = 0.1)
    Tako::Vector3 velocity_{};
    TPROPERTY(Edit, Tooltip = "戻したときに入れる、回る速さ（ラジアン / 秒）", Speed = 0.1)
    Tako::Vector3 angularVelocity_{};

    Tako::Transform start_{};
};
