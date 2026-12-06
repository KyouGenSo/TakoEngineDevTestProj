// Script/ColorSample.h
#pragma once
#include "ColorFunc.h"
#include "Gradient.h"
#include "Script.h"

/// <summary>
/// 色の作り方・変換の例。HP の割合で、Mesh の色を変える
/// </summary>
TCLASS()
class ColorSample : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    void UseColors();

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "HP が満タンのときの色")
    Tako::Color fullColor_ = Tako::Color::kGreen;
    TPROPERTY(Edit, Tooltip = "HP が 0 のときの色")
    Tako::Color emptyColor_ = Tako::Color::kRed;
    TPROPERTY(Edit, Tooltip = "HP の割合（0〜1）ごとの色。段階が無ければ、上の 2 色の間を取る")
    Tako::Gradient hpGradient_;
    TPROPERTY(Edit, ClampMin = 1, Speed = 1)
    float maxHp_ = 100.0f;

    float hp_ = 0.0f;
};
