#include "PixelArtDemoControl.h"
#include "Actor.h"
#include "Input.h"

#include <algorithm>
#include <cmath>
#include <iterator>

namespace {
    constexpr uint8_t kViewKeys[]   = { DIK_3, DIK_4, DIK_5 };
    constexpr float   kLookSpeed    = 0.004f;  // マウス 1 px で回る角度（ラジアン）
    constexpr float   kPitchLimit   = 1.4f;
    constexpr float   kStrafePeriod = 10.0f;   // T キーの、片道の秒数
    constexpr float   kCrateRange   = 1.2f;    // 木箱が動く、元の位置からの距離（m）
}

void PixelArtDemoControl::BeginPlay() {
    lastMouse_ = Tako::Input::GetInstance()->GetMousePos();
    if (const Tako::Actor* crate = GetOwner()->Resolve(crate_)) {
        crateHome_ = crate->GetTransform().translate;
    }
    ShowView(0);
}

void PixelArtDemoControl::Tick(float deltaTime) {
    const Tako::Input* input = Tako::Input::GetInstance();
    for (size_t i = 0; i < std::size(kViewKeys); ++i) {
        if (input->TriggerKey(kViewKeys[i])) {
            ShowView(i);
        }
    }
    if (Tako::Actor* pixelArt = GetOwner()->Resolve(pixelArt_)) {
        if (input->TriggerKey(DIK_1)) {
            pixelArt->SetActive(false);
        }
        if (input->TriggerKey(DIK_2)) {
            pixelArt->SetActive(true);
        }
    }
    if (input->TriggerKey(DIK_T)) {
        isStrafing_ = !isStrafing_;
        strafeTime_ = 0.0f;
    }
    MoveCamera(deltaTime);

    time_ += deltaTime;
    if (Tako::Actor* crate = GetOwner()->Resolve(crate_)) {
        crate->GetTransform().translate = crateHome_ + Tako::Vector3{ std::sin(time_ * 0.8f) * kCrateRange, 0.0f, 0.0f };
    }
}

void PixelArtDemoControl::ShowView(size_t view) {
    Tako::Actor* owner     = GetOwner();
    Tako::Actor* camera    = owner->Resolve(camera_);
    Tako::Actor* viewpoint = view < viewpoints_.size() ? owner->Resolve(viewpoints_[view]) : nullptr;
    if (camera && viewpoint) {
        camera->GetTransform() = viewpoint->GetWorldTransform();
    }
}

void PixelArtDemoControl::MoveCamera(float deltaTime) {
    const Tako::Input*  input = Tako::Input::GetInstance();
    const Tako::Vector2 mouse = input->GetMousePos();
    const Tako::Vector2 drag  = mouse - lastMouse_;
    lastMouse_                = mouse;
    Tako::Actor* camera       = GetOwner()->Resolve(camera_);
    if (!camera) {
        return;
    }

    Tako::Transform& transform = camera->GetTransform();
    if (input->PushMouse(1)) {
        transform.rotate.y += drag.x * kLookSpeed;
        transform.rotate.x = std::clamp(transform.rotate.x + drag.y * kLookSpeed, -kPitchLimit, kPitchLimit);
    }

    // 上下を向いていても、同じ高さのまま歩く。高さは E・Q だけで変える
    const Tako::Vector3 forward{ std::sin(transform.rotate.y), 0.0f, std::cos(transform.rotate.y) };
    const Tako::Vector3 right{ forward.z, 0.0f, -forward.x };
    const auto          axis = [input](BYTE positive, BYTE negative) { return static_cast<float>(input->PushKey(positive)) - static_cast<float>(input->PushKey(negative)); };
    Tako::Vector3       move = forward * axis(DIK_W, DIK_S) + right * axis(DIK_D, DIK_A) + Tako::Vector3{ 0.0f, axis(DIK_E, DIK_Q), 0.0f };
    if (move.Length() > 0.0f) {
        transform.translate += move.Normalize() * (moveSpeed_ * deltaTime);
    }
    if (isStrafing_) {
        strafeTime_ += deltaTime;
        const bool isReturning = std::fmod(strafeTime_, kStrafePeriod * 2.0f) >= kStrafePeriod;
        transform.translate += right * ((isReturning ? -strafeSpeed_ : strafeSpeed_) * deltaTime);
    }
}
