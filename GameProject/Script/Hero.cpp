// Script/Hero.cpp
#include "Hero.h"
#include "Actor.h"
#include "CharacterControllerComponent.h"
#include "Input.h"
#include "Logger.h"

void Hero::BeginPlay() {
    controller_ = GetOwner()->GetComponent<Tako::CharacterControllerComponent>();
}

// 押した瞬間の入力は Tick で読んで覚えておく（FixedTick は、1 フレームに 0 回のことも 2 回以上のこともある）
void Hero::Tick(float) {
    wantsJump_ |= Tako::Input::GetInstance()->TriggerKey(DIK_SPACE);
}

void Hero::FixedTick(float) {
    const Tako::Input* input = Tako::Input::GetInstance();
    // y（落ちる速さ）は残して、歩く向きの x と z だけを入れる
    Tako::Vector3 velocity = controller_->GetVelocity();
    velocity.x = (input->PushKey(DIK_D) ? speed_ : 0.0f) - (input->PushKey(DIK_A) ? speed_ : 0.0f);
    velocity.z = (input->PushKey(DIK_W) ? speed_ : 0.0f) - (input->PushKey(DIK_S) ? speed_ : 0.0f);
    // 立っているときだけ、上向きの速さを入れて跳ぶ
    if (wantsJump_ && controller_->IsGrounded()) {
        velocity.y = jumpSpeed_;
    }
    wantsJump_ = false;
    controller_->SetVelocity(velocity);
}

// 触れている実体（壁・床・Rigidbody・他の Character Controller）ごとに、物理のステップの後で呼ばれる。Trigger では呼ばれない
void Hero::OnControllerColliderHit(const Tako::ControllerColliderHit& hit) {
    // 上向きの面（足元の床）は飛ばして、横や上からぶつかった相手だけを見る
    if (hit.normal.y > 0.5f) {
        return;
    }
    if (hit.actor->HasTag("Enemy")) {
        Tako::Logger::Log("%s touched %s\n", GetOwner()->GetName().c_str(), hit.actor->GetName().c_str());
    }
}
