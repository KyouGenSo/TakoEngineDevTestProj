#include "PbrDemoControl.h"
#include "Actor.h"
#include "Input.h"
#include "RenderPipeline.h"

#include <iterator>

namespace {
    constexpr uint8_t kViewKeys[] = { DIK_1, DIK_2, DIK_3, DIK_4 };
    constexpr size_t  kRoomView   = 2;
}

void PbrDemoControl::BeginPlay() {
    ShowView(0);
}

void PbrDemoControl::Tick(float) {
    const Tako::Input* input = Tako::Input::GetInstance();
    for (size_t i = 0; i < std::size(kViewKeys); ++i) {
        if (input->TriggerKey(kViewKeys[i])) {
            ShowView(i);
        }
    }
    if (input->TriggerKey(DIK_E)) {
        Tako::RenderPipeline*      pipeline = Tako::RenderPipeline::GetInstance();
        Tako::AutoExposureSettings settings = pipeline->GetAutoExposure();
        settings.enabled = !settings.enabled;
        pipeline->SetAutoExposure(settings);
    }
}

void PbrDemoControl::ShowView(size_t view) {
    Tako::Actor* owner     = GetOwner();
    Tako::Actor* camera    = owner->Resolve(camera_);
    Tako::Actor* viewpoint = view < viewpoints_.size() ? owner->Resolve(viewpoints_[view]) : nullptr;
    if (camera && viewpoint) {
        camera->GetTransform() = viewpoint->GetWorldTransform();
    }
    if (Tako::Actor* sun = owner->Resolve(sun_)) {
        sun->SetActive(view != kRoomView);
    }
}
