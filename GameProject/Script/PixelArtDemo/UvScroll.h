#pragma once
#include "Script.h"
#include "Vector2.h"

/// <summary>
/// 自分の Mesh に貼った画像を流す（窓の水滴・水面の波など）
/// </summary>
TCLASS()
class UvScroll : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "UV に掛ける数。1 ÷ 画像 1 枚の大きさ（m）にする。Mesh の uvTransform は使わない", Speed = 0.01)
    Tako::Vector2 tiling_{ 1.0f, 1.0f };
    TPROPERTY(Edit, Tooltip = "1 秒に流す量（画像の幅・高さに対する割合）。x が + なら左へ、y が + なら上へ流れる", Speed = 0.001)
    Tako::Vector2 speed_{};

    Tako::Vector2 offset_{};
};
