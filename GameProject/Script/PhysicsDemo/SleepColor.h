#pragma once
#include "ColorFunc.h"
#include "Script.h"

/// <summary>
/// 同じ Actor の Rigidbody が寝ている間、Mesh の色を変える。Z キーで寝かせ、X キーで起こす
/// </summary>
TCLASS(Requires = "RigidbodyComponent")
class SleepColor : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "寝ている間の色")
    Tako::Color sleepingColor_{ 0.45f, 0.45f, 0.45f, 1.0f };
    TPROPERTY(Edit, Tooltip = "起きている間の色")
    Tako::Color awakeColor_{ 1.0f, 0.55f, 0.1f, 1.0f      };
};
