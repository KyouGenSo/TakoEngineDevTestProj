#include "ColorPalette.h"
#include "Actor.h"
#include "RandomEngine.h"
#include "UILayout.h"
#include "UILayoutComponent.h"

#include <format>

namespace {
    constexpr int32_t kGradientSteps = 64;  // UI の Gradient_0〜63
    constexpr int32_t kRandomCount   = 4;   // UI の Hue0〜3・Between0〜3
}

void ColorPalette::BeginPlay() {
    // 名前の付いた色
    Paint("White", Tako::Color::kWhite);
    Paint("Black", Tako::Color::kBlack);
    Paint("Clear", Tako::Color::kClear);
    Paint("Red", Tako::Color::kRed);
    Paint("Green", Tako::Color::kGreen);
    Paint("Blue", Tako::Color::kBlue);
    Paint("Yellow", Tako::Color::kYellow);
    Paint("Cyan", Tako::Color::kCyan);
    Paint("Magenta", Tako::Color::kMagenta);
    Paint("Gray", Tako::Color::kGray);

    // 作る：数・16 進数・0〜255・HSV（色相を半周回すと反対の色）・色温度
    const Tako::Color orange = Tako::Color(1.0f, 0.5f, 0.0f);
    const Tako::Color sky    = Tako::Color::FromHex(0x3FA7FF);
    const Tako::Color paint  = Tako::Color32(255, 136, 0);
    const Tako::Color violet = Tako::Color::FromHSV(0.8f, 0.6f, 1.0f);
    Tako::ColorHSV    hsv    = violet.ToHSV();
    hsv.h += 0.5f;
    Paint("Number", orange);
    Paint("Hex", sky);
    Paint("Color32", paint);
    Paint("HSV", violet);
    Paint("Opposite", hsv.ToColor());
    for (const float kelvin : { 1900.0f, 3000.0f, 6600.0f, 12000.0f }) {
        Paint(std::format("Kelvin{}", static_cast<int32_t>(kelvin)), Tako::Color::FromKelvin(kelvin));
    }

    // 変える：アルファ・数との掛け算（a にも掛かる）・2 色の間・色で染める・足し算と引き算（a も足し引きする）
    Paint("WithAlpha", sky.WithAlpha(0.5f));
    Paint("Times", Tako::Color::kWhite * 0.5f);
    Paint("LerpRedOrange", Tako::Color::Lerp(Tako::Color::kRed, orange, 0.5f));
    Paint("Lerp", Tako::Color::Lerp(Tako::Color::kGreen, Tako::Color::kRed, 0.5f));
    Paint("LerpHSV", Tako::Color::LerpHSV(Tako::Color::kGreen, Tako::Color::kRed, 0.5f));
    Paint("Tinted", paint * Tako::Color::kGray);
    Paint("Plus", Tako::Color::kRed + Tako::Color::kBlue);
    Paint("Minus", (Tako::Color::kWhite - Tako::Color::kRed).WithAlpha(1.0f));

    // 画面の値（sRGB）と光の強さ（リニア）。1 を超える色は、色合いを保ったまま強さを倍率にする
    Paint("ToLinear", Tako::Color::kGray.ToLinear());
    Paint("ToSRGB", Tako::Color::kGray.ToSRGB());
    const Tako::Color hdr  = Tako::Color(4.0f, 2.0f, 0.5f).ToLinear();
    const Tako::Color back = hdr.ToSRGB();
    if (Tako::UILayout* layout = FindLayout()) {
        layout->SetText("HdrText", std::format("Color(4, 2, 0.5).ToLinear() = ({:.2f}, {:.2f}, {:.2f})　ToSRGB() で ({:.2f}, {:.2f}, {:.2f}) に戻る",
            hdr.r, hdr.g, hdr.b, back.r, back.g, back.b));
    }

    PaintRandom();
}

void ColorPalette::Tick(float deltaTime) {
    randomTimer_ += deltaTime;
    if (randomTimer_ >= randomInterval_) {
        randomTimer_ = 0.0f;
        PaintRandom();
    }
    // 毎フレーム塗る（Play 中に Inspector で段階を変えても、すぐに帯に出る）
    if (Tako::UILayout* layout = FindLayout()) {
        for (int32_t i = 0; i < kGradientSteps; ++i) {
            layout->SetColor(std::format("Gradient_{}", i), gradient_.Evaluate(static_cast<float>(i) / (kGradientSteps - 1)));
        }
    }
}

void ColorPalette::Paint(const std::string& name, const Tako::Color& color) {
    Tako::UILayout* layout = FindLayout();
    if (!layout) {
        return;
    }
    layout->SetColor("Swatch_" + name, color);
    layout->SetText("Hex_" + name, std::format("#{:06X}  a {:.2f}", color.ToColor32().ToHex(), color.a));
}

void ColorPalette::PaintRandom() {
    Tako::RandomEngine* random = Tako::RandomEngine::GetInstance();
    for (int32_t i = 0; i < kRandomCount; ++i) {
        Paint(std::format("Hue{}", i), random->GetHueColor(0.8f, 1.0f));
        Paint(std::format("Between{}", i), random->GetColor(randomFrom_, randomTo_));
    }
}

Tako::UILayout* ColorPalette::FindLayout() {
    Tako::UILayoutComponent* ui = GetOwner()->GetComponent<Tako::UILayoutComponent>();
    return ui ? &ui->GetLayout() : nullptr;
}
