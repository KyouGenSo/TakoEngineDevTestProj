#pragma once
#include "ColorFunc.h"
#include "Gradient.h"
#include "Script.h"

#include <string>

namespace Tako {
    class UILayout;
}

/// <summary>
/// ColorDemo の視点 3。Color の作り方・変換・乱数・Gradient の結果を、同じ Actor の UI の見本に塗り、16 進数を書く
/// </summary>
TCLASS()
class ColorPalette : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    /// <summary>
    /// 見本 Swatch_{name} を塗り、Hex_{name} に #RRGGBB と a を書く
    /// </summary>
    void Paint(const std::string& name, const Tako::Color& color);

    void PaintRandom();

    Tako::UILayout* FindLayout();

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "下の帯の色。Inspector の Preview の帯と同じに見えるのが正しい")
    Tako::Gradient gradient_;
    TPROPERTY(Edit, Tooltip = "GetColor の 1 色目")
    Tako::Color randomFrom_ = Tako::Color::kGreen;
    TPROPERTY(Edit, Tooltip = "GetColor の 2 色目")
    Tako::Color randomTo_ = Tako::Color::kRed;
    TPROPERTY(Edit, ClampMin = 0.1, Speed = 0.1, Tooltip = "乱数の見本を引き直す間隔（秒）")
    float randomInterval_ = 1.0f;

    float randomTimer_ = 0.0f;
};
