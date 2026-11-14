#include "ColorDemoControl.h"
#include "Actor.h"
#include "BaseScene.h"
#include "Input.h"
#include "RenderPipeline.h"
#include "UILayout.h"
#include "UILayoutComponent.h"

#include "Script/ToneMapSample.h"

#include <format>

namespace {
    constexpr int32_t     kViewCount              = 3;
    constexpr const char* kViewNames[kViewCount]  = { "値の段", "ライト・HDR", "Color の API" };
    constexpr uint8_t     kViewKeys[kViewCount]   = { DIK_1, DIK_2, DIK_3 };
}

void ColorDemoControl::BeginPlay() {
    ShowView(0);
}

void ColorDemoControl::Tick(float) {
    const Tako::Input* input = Tako::Input::GetInstance();
    for (int32_t i = 0; i < kViewCount; ++i) {
        if (input->TriggerKey(kViewKeys[i])) {
            ShowView(i);
        }
    }

    Tako::UILayoutComponent* ui = GetOwner()->GetComponent<Tako::UILayoutComponent>();
    if (!ui) {
        return;
    }
    // Engine Settings で変えても同じ値が出るよう、毎フレーム RenderPipeline から読む
    const Tako::ToneMapSettings& toneMap = Tako::RenderPipeline::GetInstance()->GetToneMap();
    const ToneMapSample*         sample  = GetOwner()->GetScript<ToneMapSample>();
    ui->GetLayout().SetText("Status", std::format("[{}] {}　｜　1〜3 視点　｜　T トーンマップ：{}　｜　↑↓ 露出：{:+.1f} EV　｜　B ブルーム：{}",
        view_ + 1, kViewNames[view_], Tako::kToneMappingNames[static_cast<size_t>(toneMap.mode)], toneMap.exposure,
        sample && sample->IsBloomOn() ? "オン" : "オフ"));
}

void ColorDemoControl::ShowView(int32_t view) {
    view_ = view;
    Tako::Actor* owner     = GetOwner();
    Tako::Actor* camera    = owner->Resolve(camera_);
    Tako::Actor* viewpoint = view < static_cast<int32_t>(viewpoints_.size()) ? owner->Resolve(viewpoints_[view]) : nullptr;
    if (camera && viewpoint) {
        camera->GetTransform() = viewpoint->GetWorldTransform();
    }
    for (int32_t i = 0; i < kViewCount; ++i) {
        for (Tako::Actor* actor : owner->GetScene()->FindActorsWithTag(std::format("View{}", i + 1))) {
            actor->SetActive(i == view);
        }
    }
}
