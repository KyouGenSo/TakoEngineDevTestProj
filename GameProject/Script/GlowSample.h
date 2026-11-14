// Script/GlowSample.h
#pragma once
#include "ColorFunc.h"
#include "Script.h"

/// <summary>
/// 同じ Actor の Mesh を、1 を超える色（HDR）で光らせる
/// </summary>
TCLASS()
class GlowSample : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, HDR, Tooltip = "1 を超えると光る（シーンでは 1 を超えたまま計算され、ブルームの元になる）")
    Tako::Color glowColor_ = Tako::Color(4.0f, 2.0f, 0.5f);
};
