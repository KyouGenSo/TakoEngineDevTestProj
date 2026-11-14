// Script/ColorSample.cpp
#include "ColorSample.h"
#include "Actor.h"
#include "Logger.h"
#include "MeshComponent.h"
#include "Object3d.h"
#include "RandomEngine.h"

void ColorSample::BeginPlay() {
    hp_ = maxHp_;
    UseColors();
}

void ColorSample::Tick(float deltaTime) {
    // 5 秒で 0 まで減り、満タンに戻るのを繰り返す（色の変わり方を見る用）
    hp_ -= maxHp_ / 5.0f * deltaTime;
    if (hp_ <= 0.0f) {
        hp_ = maxHp_;
    }
    Tako::MeshComponent* mesh   = GetOwner()->GetComponent<Tako::MeshComponent>();
    Tako::Object3d*      object = mesh ? mesh->GetObject3d() : nullptr;
    if (!object) {
        return;
    }
    // HP の割合で色を決める。段階が無ければ、0 と満タンの色の間を色相環に沿って取る
    const float ratio = hp_ / maxHp_;
    const Tako::Color color = hpGradient_.keys.empty() ? Tako::Color::LerpHSV(emptyColor_, fullColor_, ratio) : hpGradient_.Evaluate(ratio);
    object->SetMaterialColor(color);
}

void ColorSample::UseColors() {
    // 作る：名前・数（a を省くと 1）・16 進数・0〜255・HSV・色温度
    const Tako::Color red    = Tako::Color::kRed;
    const Tako::Color orange = Tako::Color(1.0f, 0.5f, 0.0f);
    const Tako::Color sky    = Tako::Color::FromHex(0x3FA7FF);
    const Tako::Color paint  = Tako::Color32(255, 136, 0);
    const Tako::Color violet = Tako::Color::FromHSV(0.8f, 0.6f, 1.0f);
    const Tako::Color candle = Tako::Color::FromKelvin(1900.0f);
    // 変える：アルファだけ・2 色の間（成分ごと・色相環に沿って）・色で染める
    const Tako::Color ghost  = sky.WithAlpha(0.5f);
    const Tako::Color middle = Tako::Color::Lerp(red, orange, 0.5f);
    const Tako::Color yellow = Tako::Color::LerpHSV(Tako::Color::kGreen, red, 0.5f);
    const Tako::Color tinted = paint * Tako::Color::kGray;
    // 変換する：HSV で色相を半周回す（反対の色）・0〜255 と 16 進数
    Tako::ColorHSV hsv = violet.ToHSV();
    hsv.h += 0.5f;
    const Tako::Color   opposite = hsv.ToColor();
    const Tako::Color32 bytes    = candle.ToColor32();
    Tako::Logger::Log("candle: #%06X (%d, %d, %d)\n", bytes.ToHex(), bytes.r, bytes.g, bytes.b);
    // ランダム：色相だけ・2 色の間
    Tako::RandomEngine* random  = Tako::RandomEngine::GetInstance();
    const Tako::Color   rainbow = random->GetHueColor(0.8f, 1.0f);
    const Tako::Color   between = random->GetColor(fullColor_, emptyColor_);
    Tako::Logger::Log("yellow: %.2f %.2f %.2f, opposite: %.2f %.2f %.2f\n", yellow.r, yellow.g, yellow.b, opposite.r, opposite.g, opposite.b);
    Tako::Logger::Log("ghost a: %.2f, middle g: %.2f, tinted r: %.2f, rainbow s: %.2f, between g: %.2f\n", ghost.a, middle.g, tinted.r, rainbow.ToHSV().s, between.g);
}
