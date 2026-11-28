// Script/Rocket.cpp
#include "Rocket.h"
#include "Actor.h"
#include "RigidbodyComponent.h"

void Rocket::BeginPlay() {
    body_ = GetOwner()->GetComponent<Tako::RigidbodyComponent>();
}

// 押し続ける力は、FixedTick で毎回掛ける（フレームレートが変わっても、同じ強さになる）
void Rocket::FixedTick(float) {
    body_->AddForce({ 0.0f, 30.0f, 0.0f });
}

// 1 回だけの衝撃は、AddImpulse で掛ける（ジャンプ、弾が当たった、など）。ここでは、当たった面から離れる向きへ弾く
void Rocket::OnCollisionEnter(const Tako::Collision& collision) {
    body_->AddImpulse(collision.normal * 5.0f);
}
