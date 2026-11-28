#include "DemoPlayer.h"
#include "Actor.h"
#include "CharacterControllerComponent.h"
#include "Input.h"
#include "MeshComponent.h"
#include "PhysicsWorld.h"
#include "UILayout.h"
#include "UILayoutComponent.h"

#include <format>
#include <iterator>
#include <limits>

namespace {
    constexpr uint8_t kStationKeys[] = { DIK_1, DIK_2, DIK_3, DIK_4, DIK_5, DIK_6, DIK_7, DIK_8, DIK_9 };
    constexpr float   kMeshHeight    = 3.0f;  // Player の Mesh（white_cube.gltf）の一辺
    constexpr float   kDropHeight    = 0.1f;  // 区画へ移るときに、床から浮かせる高さ
}

void DemoPlayer::BeginPlay() {
    controller_  = GetOwner()->GetComponent<Tako::CharacterControllerComponent>();
    standHeight_ = controller_->GetHeight();
}

void DemoPlayer::Tick(float) {
    const Tako::Input* input = Tako::Input::GetInstance();
    Tako::Actor*       owner = GetOwner();
    for (size_t i = 0; i < stations_.size() && i < std::size(kStationKeys); ++i) {
        const Tako::Actor* station = input->TriggerKey(kStationKeys[i]) ? owner->Resolve(stations_[i]) : nullptr;
        if (station) {
            // Transform を書き換えると、キャラクターはその位置へ置き直される。Actor の位置は、立ったときのカプセルの中心
            owner->GetTransform().translate = station->GetWorldPosition() + Tako::Vector3{ 0.0f, standHeight_ * 0.5f + kDropHeight, 0.0f };
            controller_->SetVelocity({});
        }
    }
    if (input->TriggerKey(DIK_C)) {
        ToggleCrouch();
    }
    if (input->TriggerKey(DIK_G)) {
        controller_->SetRidesMovingGround(!controller_->RidesMovingGround());
    }
    if (input->TriggerKey(DIK_F)) {
        if (const Tako::Actor* wall = owner->Resolve(ghostWall_)) {
            isGhost_ = !isGhost_;
            Tako::PhysicsWorld::GetInstance()->IgnoreCollision(owner, wall, isGhost_);
        }
    }
    UpdateHud();
}

void DemoPlayer::OnControllerColliderHit(const Tako::ControllerColliderHit& hit) {
    // 足元の床は GetGroundActor で出すので、横や上から触れた相手だけを控える
    if (hit.normal.y <= 0.5f) {
        lastTouched_ = hit.actor->GetName();
    }
}

void DemoPlayer::ToggleCrouch() {
    const float height = controller_->GetHeight() < standHeight_ ? standHeight_ : crouchHeight_;
    // 伸ばした先がふさがっていると、形は変わらずに false が返る
    isBlocked_ = !controller_->SetHeight(height);
    if (isBlocked_) {
        return;
    }
    // SetHeight は足元を保つ（Actor の位置は変わらず、カプセルが下へ寄る）ので、Mesh も同じだけ下げる
    if (Tako::MeshComponent* mesh = GetOwner()->GetComponent<Tako::MeshComponent>()) {
        Tako::Transform offset = mesh->GetOffset();
        offset.scale.y     = height / kMeshHeight;
        offset.translate.y = (height - standHeight_) * 0.5f;
        mesh->SetOffset(offset);
    }
}

void DemoPlayer::UpdateHud() {
    const Tako::Actor*       owner = GetOwner();
    const Tako::Actor*       hud   = owner->Resolve(hud_);
    Tako::UILayoutComponent* ui    = hud ? hud->GetComponent<Tako::UILayoutComponent>() : nullptr;
    if (!ui) {
        return;
    }

    const Tako::Vector3 position        = owner->GetWorldPosition();
    size_t              nearest         = notes_.size();
    float               nearestDistance = (std::numeric_limits<float>::max)();
    for (size_t i = 0; i < stations_.size(); ++i) {
        if (const Tako::Actor* station = owner->Resolve(stations_[i])) {
            const float distance = position.DistanceSquared(station->GetWorldPosition());
            if (distance < nearestDistance) {
                nearest         = i;
                nearestDistance = distance;
            }
        }
    }
    Tako::UILayout& layout = ui->GetLayout();
    layout.SetText("Note", nearest < notes_.size() ? notes_[nearest] : std::string{});

    const Tako::Actor*  ground = controller_->GetGroundActor();
    const Tako::Vector3 normal = controller_->GetGroundNormal();
    layout.SetText("Status", std::format(
        "WASD 歩く　Space 跳ぶ　1〜{} 区画へ移る　R 置き直す　Z / X 寝かせる・起こす　M モーターを逆に\n"
        "C しゃがむ：全長 {:.1f}{}　｜　G 動く床に付いていく：{}　｜　F 壁をすり抜ける：{}\n"
        "足元：{}　面の向き ({:.2f}, {:.2f}, {:.2f})　接地：{}　急な面：{}　触れた物：{}",
        stations_.size(), controller_->GetHeight(), isBlocked_ ? "（頭の上がふさがっていて立てない）" : "",
        controller_->RidesMovingGround() ? "オン" : "オフ", isGhost_ ? "オン" : "オフ",
        ground ? ground->GetName() : std::string{ "-" }, normal.x, normal.y, normal.z,
        controller_->IsGrounded() ? "はい" : "いいえ", controller_->IsOnSteepGround() ? "はい" : "いいえ", lastTouched_));
}
