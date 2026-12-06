#include "Respawn.h"
#include "Actor.h"
#include "Input.h"
#include "RigidbodyComponent.h"

void Respawn::BeginPlay() {
    start_ = GetOwner()->GetTransform();
    Reset();
    if (interval_ > 0.0f) {
        SetTimer(interval_, [this] { Reset(); }, false);
    }
}

void Respawn::Tick(float) {
    if (Tako::Input::GetInstance()->TriggerKey(DIK_R)) {
        Reset();
    }
}

// Transform を書き換えた剛体は、次のステップの前にその位置へ置き直される（速度は、置き直しても残る）
void Respawn::Reset() {
    GetOwner()->GetTransform() = start_;
    if (Tako::RigidbodyComponent* body = GetOwner()->GetComponent<Tako::RigidbodyComponent>()) {
        body->SetLinearVelocity(velocity_);
        body->SetAngularVelocity(angularVelocity_);
        body->WakeUp();
    }
}
