#pragma once
#include "Script.h"

#include <numbers>

/// <summary>
/// つり下げた物を、Actor の位置を支点にして左右に揺らす
/// </summary>
TCLASS()
class Sway : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Angle, Tooltip = "揺れる角度（度）", Speed = 0.1)
    float angle_  = std::numbers::pi_v<float> / 30.0f;
    TPROPERTY(Edit, Tooltip = "1 往復の時間（秒）", ClampMin = 0.1, Speed = 0.05)
    float period_ = 3.0f;
    TPROPERTY(Edit, Tooltip = "揺れ始めのずれ（0〜1 で 1 往復）。並べた物の動きをずらす", Speed = 0.01)
    float phase_  = 0.0f;

    float time_ = 0.0f;
};
