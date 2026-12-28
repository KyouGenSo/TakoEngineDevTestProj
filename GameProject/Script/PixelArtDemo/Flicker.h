#pragma once
#include "Script.h"

/// <summary>
/// 切れかけた看板のように、子の Actor をときどき点滅させる
/// </summary>
TCLASS()
class Flicker : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "点滅を繰り返す間隔（秒）", ClampMin = 0.1, Speed = 0.1)
    float   interval_     = 5.0f;
    TPROPERTY(Edit, Tooltip = "1 回に消える数", ClampMin = 0)
    int32_t blinks_       = 3;
    TPROPERTY(Edit, Tooltip = "消えて、また点くまでの時間（秒）。前の半分の間、消えている", ClampMin = 0.02, Speed = 0.01)
    float   blinkSeconds_ = 0.18f;
    TPROPERTY(Edit, Tooltip = "始まりのずれ（0〜1 で 1 回分の間隔）", Speed = 0.01)
    float   phase_        = 0.0f;

    float time_ = 0.0f;
};
