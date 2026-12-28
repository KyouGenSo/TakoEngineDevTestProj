#include "NetworkPlayer.h"
#include "Actor.h"
#include "BaseScene.h"
#include "CharacterControllerComponent.h"
#include "Input.h"
#include "MeshComponent.h"
#include "NetworkBall.h"
#include "NetworkCharacterComponent.h"
#include "NetworkDemoGame.h"
#include "NetworkObjectComponent.h"
#include "Object3d.h"

#include <cmath>

namespace {
    constexpr int32_t kMaxJumps      = 2;
    constexpr float   kCheerSeconds  = 0.5f;
    constexpr float   kShotInterval  = 2.0f;
    constexpr float   kMuzzleForward = 1.0f;
}

void NetworkPlayer::BeginPlay() {
    controller_ = GetOwner()->GetComponent<Tako::CharacterControllerComponent>();
    object_     = GetOwner()->GetComponent<Tako::NetworkObjectComponent>();

    GetOwner()->GetComponent<Tako::NetworkCharacterComponent>()->SetMovement<NetworkPlayerInput>(
        state_, [this] { return ReadInput(); }, [this](const NetworkPlayerInput& input, float) { Move(input); });

    object_->RegisterRpc<NetworkShot>(this, "Shoot", [this](const NetworkShot& shot, Tako::ClientId) { Shoot(shot); });
    object_->RegisterRpc(this, "RequestCheer", [this](Tako::ClientId) { object_->SendRpc(Tako::RpcTarget::ClientsAndHost, "Cheer"); });
    object_->RegisterRpc(this, "Cheer", [this](Tako::ClientId) { cheerTime_ = kCheerSeconds; });
    ApplyColor();
}

void NetworkPlayer::Tick(float deltaTime) {
    if (cheerTime_ > 0.0f) {
        cheerTime_ -= deltaTime;
        ApplyColor();
    }
    if (!object_->IsOwner()) {
        return;
    }
    const Tako::Input* input     = Tako::Input::GetInstance();
    const bool         isAuto    = NetworkDemoGame::IsAutopilot();
    const float        yaw       = GetOwner()->GetTransform().rotate.y;
    bool               wantsShot = input->TriggerKey(DIK_E);
    shotTimer_ -= deltaTime;
    if (isAuto && shotTimer_ <= 0.0f) {
        shotTimer_ = kShotInterval;
        wantsShot  = true;
    }
    if (wantsShot) {
        object_->SendRpc(Tako::RpcTarget::Server, "Shoot", NetworkShot{ { std::sin(yaw), 0.0f, std::cos(yaw) } });
    }
    if (input->TriggerKey(DIK_Q)) {
        object_->SendRpc(Tako::RpcTarget::Server, "RequestCheer");
    }
}

void NetworkPlayer::OnReplicated() {
    ApplyColor();
}

void NetworkPlayer::SetColor(const Tako::Vector4& color) {
    color_ = color;
    ApplyColor();
}

NetworkPlayerInput NetworkPlayer::ReadInput() const {
    if (NetworkDemoGame::IsAutopilot()) {
        return NetworkDemoGame::MakeAutopilotInput();
    }
    const Tako::Input* input = Tako::Input::GetInstance();
    NetworkPlayerInput result;
    result.move.x = (input->PushKey(DIK_D) ? 1.0f : 0.0f) - (input->PushKey(DIK_A) ? 1.0f : 0.0f);
    result.move.y = (input->PushKey(DIK_W) ? 1.0f : 0.0f) - (input->PushKey(DIK_S) ? 1.0f : 0.0f);
    result.jump   = input->PushKey(DIK_SPACE);
    return result;
}

// 持ち主の PC とサーバーの両方で、同じ入力から同じ動きになるように書く。input はクライアントが書いた値なので、長さを 1 までに抑える
void NetworkPlayer::Move(const NetworkPlayerInput& input) {
    Tako::Vector2 move   = input.move;
    const float   length = std::sqrt(move.x * move.x + move.y * move.y);
    if (length > 1.0f) {
        move.x /= length;
        move.y /= length;
    }
    Tako::Vector3 velocity = controller_->GetVelocity();
    velocity.x             = move.x * speed_;
    velocity.z             = move.y * speed_;

    if (controller_->IsGrounded()) {
        state_.jumpsLeft = kMaxJumps;
    }
    if (input.jump && !state_.wasJumpPressed && state_.jumpsLeft > 0) {
        --state_.jumpsLeft;
        velocity.y = jumpSpeed_;
    }
    state_.wasJumpPressed = input.jump;
    controller_->SetVelocity(velocity);

    if (length > 0.0f) {
        GetOwner()->GetTransform().rotate.y = std::atan2(move.x, move.y);
    }
}

// サーバーで呼ばれる
void NetworkPlayer::Shoot(const NetworkShot& shot) {
    const float length = shot.direction.Length();
    if (length <= 0.0f) {
        return;
    }
    const Tako::Vector3 direction = shot.direction * (1.0f / length);
    Tako::Actor*        ball      = GetOwner()->GetScene()->Spawn("NetworkBall");
    if (!ball) {
        return;
    }
    ball->GetTransform().translate = GetOwner()->GetWorldPosition() + direction * kMuzzleForward;
    ball->GetScript<NetworkBall>()->Launch(GetOwner()->GetId(), direction);
}

void NetworkPlayer::ApplyColor() {
    Tako::MeshComponent* mesh   = GetOwner()->GetComponent<Tako::MeshComponent>();
    Tako::Object3d*      object = mesh ? mesh->GetObject3d() : nullptr;
    if (object) {
        object->SetMaterialColor(cheerTime_ > 0.0f ? Tako::Vector4{ 1.0f, 1.0f, 1.0f, 1.0f } : color_);
    }
}
