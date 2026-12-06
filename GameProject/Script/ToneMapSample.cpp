// Script/ToneMapSample.cpp
#include "ToneMapSample.h"
#include "Input.h"
#include "PostEffectManager.h"
#include "RenderPipeline.h"

void ToneMapSample::BeginPlay() {
    saved_ = Tako::RenderPipeline::GetInstance()->GetToneMap();
}

void ToneMapSample::Tick(float) {
    const Tako::Input*           input    = Tako::Input::GetInstance();
    Tako::RenderPipeline*        pipeline = Tako::RenderPipeline::GetInstance();
    const Tako::ToneMapSettings& toneMap  = pipeline->GetToneMap();
    // T：トーンマップを None と ACES で切り替える
    if (input->TriggerKey(DIK_T)) {
        pipeline->SetToneMapping(toneMap.mode == Tako::ToneMapping::None ? Tako::ToneMapping::ACES : Tako::ToneMapping::None);
        changed_ = true;
    }
    // ↑・↓：露出を 0.5 EV ずつ変える（1 EV 上げると 2 倍の明るさ）
    if (input->TriggerKey(DIK_UP)) {
        pipeline->SetExposure(toneMap.exposure + 0.5f);
        changed_ = true;
    }
    if (input->TriggerKey(DIK_DOWN)) {
        pipeline->SetExposure(toneMap.exposure - 0.5f);
        changed_ = true;
    }
    // B：ブルームを足す・外す。tint も画面の値（sRGB）で書く（エンジンがリニアに直す）
    if (input->TriggerKey(DIK_B)) {
        Tako::PostEffectManager* effects = Tako::PostEffectManager::GetInstance();
        if (bloomId_ == 0) {
            bloomId_ = effects->AddEffect("Bloom", Tako::BloomParam{ .intensity = 1.0f, .threshold = bloomThreshold_, .scatter = 0.7f, .tint = { bloomTint_.r, bloomTint_.g, bloomTint_.b } });
        } else {
            effects->RemoveEffect(bloomId_);
            bloomId_ = 0;
        }
    }
}

void ToneMapSample::EndPlay() {
    // 足したブルームを外し、このスクリプトが変えた値だけを Play の前に戻す（Engine Settings の値を書き換えたままにしない）
    if (bloomId_ != 0) {
        Tako::PostEffectManager::GetInstance()->RemoveEffect(bloomId_);
        bloomId_ = 0;
    }
    if (changed_) {
        Tako::RenderPipeline::GetInstance()->SetToneMapping(saved_.mode);
        Tako::RenderPipeline::GetInstance()->SetExposure(saved_.exposure);
    }
}
