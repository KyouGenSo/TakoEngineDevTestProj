#include "FogDemoPlayer.h"
#include "Actor.h"
#include "CharacterControllerComponent.h"
#include "GroundFog.h"
#include "Input.h"
#include "PhysicsWorld.h"
#include "RigidbodyComponent.h"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace {
    constexpr float kWalkingSpeed = 0.5f;   // 水平の速さがこれ（m/s）より速ければ、その向きへ振り向く
    constexpr float kMinAirTime   = 0.15f;  // 地面を離れていた秒数がこれより短い接地は、着地として扱わない
    constexpr float kBombRadius   = 0.35f;  // 爆弾の球の半径（m）
    constexpr float kBombDistance = 1.5f;   // 爆弾を置く、足元からの距離（m）
    constexpr float kSlamDistance = 1.4f;   // 叩きつける、足元からの距離（m）
}

void FogDemoPlayer::BeginPlay() {
    controller_ = GetOwner()->GetComponent<Tako::CharacterControllerComponent>();
}

void FogDemoPlayer::Tick(float deltaTime) {
    const Tako::Input*  input    = Tako::Input::GetInstance();
    Tako::Actor*        owner    = GetOwner();
    const Tako::Vector3 velocity = controller_->GetVelocity();
    const bool          grounded = controller_->IsGrounded();

    // Hero は Actor を回さないので、歩いた向きをここで覚えて、剣と爆弾の向きに使う
    if (velocity.x * velocity.x + velocity.z * velocity.z > kWalkingSpeed * kWalkingSpeed) {
        const float turn = std::remainder(std::atan2(velocity.x, velocity.z) - facing_, 2.0f * std::numbers::pi_v<float>);
        facing_ += std::clamp(turn, -turnSpeed_ * deltaTime, turnSpeed_ * deltaTime);
    }
    const Tako::Vector3 forward{ std::sin(facing_), 0.0f, std::cos(facing_) };
    const Tako::Vector3 feet = owner->GetWorldPosition() - Tako::Vector3{ 0.0f, controller_->GetHeight() * 0.5f, 0.0f };

    if (input->TriggerKey(DIK_J)) {
        swingSide_     = -swingSide_;
        swingProgress_ = 0.0f;
        wantsSlam_     = !grounded;
    }
    swingProgress_ = (std::min)(swingProgress_ + deltaTime / swingTime_, 1.0f);
    if (Tako::Actor* pivot = owner->Resolve(swordPivot_)) {
        // 振り終わりの向きが、反対側への次の振りの始まりになる
        const float eased = swingProgress_ * swingProgress_ * (3.0f - 2.0f * swingProgress_);
        pivot->GetTransform().rotate.y = facing_ + swingSide_ * swingArc_ * (0.5f - eased);
    }

    if (grounded) {
        if (airTime_ > kMinAirTime) {
            if (wantsSlam_) {
                // ジャンプ斬り：前の地面を叩いて、霧を叩き上げる
                Burst(feet + forward * kSlamDistance, 2.8f, 24.0f, 2.5f, 0.35f, 6.0f);
            } else {
                Burst(feet, 1.8f, 16.0f, 2.0f, 0.25f);
            }
        }
        airTime_   = 0.0f;
        wantsSlam_ = false;
    } else {
        // 跳んだ瞬間は、足元へ霧が集まる
        if (airTime_ == 0.0f && velocity.y > 1.0f) {
            Burst(feet, 1.8f, -16.0f, 0.0f, 0.2f);
        }
        airTime_ += deltaTime;
    }

    Tako::Actor* bomb = owner->Resolve(bomb_);
    if (bomb && bombTimer_ > 0.0f) {
        bombTimer_ -= deltaTime;
        if (bombTimer_ <= 0.0f) {
            Explode(*bomb);
        }
    } else if (bomb && input->TriggerKey(DIK_K)) {
        bomb->SetWorldPosition(feet + forward * kBombDistance + Tako::Vector3{ 0.0f, kBombRadius, 0.0f });
        bomb->SetActive(true);
        bombTimer_ = fuse_;
    }

    if (input->TriggerKey(DIK_R)) {
        const Tako::Actor* fogActor = owner->Resolve(fog_);
        if (GroundFog* fog = fogActor ? fogActor->GetScript<GroundFog>() : nullptr) {
            fog->Reset();
        }
    }
}

void FogDemoPlayer::Burst(const Tako::Vector3& center, float radius, float source, float lift, float seconds, float clear) const {
    const Tako::Actor* fogActor = GetOwner()->Resolve(fog_);
    if (GroundFog* fog = fogActor ? fogActor->GetScript<GroundFog>() : nullptr) {
        const Tako::Vector2 point{ center.x, center.z };
        fog->AddBurst({ .from = point, .to = point, .radius = radius, .clear = clear, .source = source, .lift = lift }, seconds);
    }
}

void FogDemoPlayer::Explode(Tako::Actor& bomb) {
    const Tako::Vector3 center = bomb.GetWorldPosition();
    Burst(center, blastRadius_, 24.0f, 2.0f, 0.5f, 10.0f);
    for (Tako::Actor* actor : Tako::PhysicsWorld::GetInstance()->OverlapSphere(center, blastRadius_)) {
        if (Tako::RigidbodyComponent* body = actor->GetComponent<Tako::RigidbodyComponent>()) {
            // 少し上向きに飛ばす
            const Tako::Vector3 away = (actor->GetWorldPosition() - center).Normalize() + Tako::Vector3{ 0.0f, 0.6f, 0.0f };
            body->AddImpulse(away * blastImpulse_);
        }
    }
    bomb.SetActive(false);
}
