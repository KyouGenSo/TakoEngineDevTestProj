// Script/ToneMapSample.h
#pragma once
#include "ColorFunc.h"
#include "RenderEvent.h"
#include "Script.h"

#include <cstdint>

/// <summary>
/// トーンマップ（T）・露出（↑↓）・ブルーム（B）を、キーで切り替えて見比べる
/// </summary>
TCLASS()
class ToneMapSample : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

    void EndPlay() override;

    //=====================================
    //Getter
    //=====================================
    bool IsBloomOn() const { return bloomId_ != 0; }

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "B で足すブルームの色")
    Tako::Color bloomTint_ = Tako::Color::kWhite;
    TPROPERTY(Edit, Tooltip = "これより明るい所が光る（リニアの明るさ。1 なら、ほぼ 1 を超える色だけ）", ClampMin = 0, Speed = 0.05)
    float bloomThreshold_ = 1.0f;

    Tako::ToneMapSettings saved_;            // Play を始めたときの値
    bool                  changed_ = false;  // トーンマップか露出を、このスクリプトが変えたか
    uint32_t              bloomId_ = 0;      // 足したブルームの番号（0 なら足していない）
};
