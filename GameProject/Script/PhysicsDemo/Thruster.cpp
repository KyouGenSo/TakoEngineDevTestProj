#include "Thruster.h"
#include "Actor.h"
#include "Mat4x4Func.h"
#include "RigidbodyComponent.h"

void Thruster::BeginPlay() {
    body_ = GetOwner()->GetComponent<Tako::RigidbodyComponent>();
    // 衝撃は 1 回で速度が変わるので、ステップごとではなく間隔を空けて入れる
    if (mode_ == Mode::Impulse) {
        SetTimer(interval_, [this] { body_->AddImpulse(vector_); }, true);
    } else if (mode_ == Mode::ImpulseAtPosition) {
        SetTimer(interval_, [this] { body_->AddImpulseAtPosition(vector_, WorldPoint()); }, true);
    }
}

void Thruster::FixedTick(float) {
    switch (mode_) {
    case Mode::Force:
        body_->AddForce(vector_);
        break;
    case Mode::Torque:
        body_->AddTorque(vector_);
        break;
    case Mode::ForceAtPosition:
        body_->AddForceAtPosition(vector_, WorldPoint());
        break;
    case Mode::Impulse:
    case Mode::ImpulseAtPosition:
        break;
    }
}

Tako::Vector3 Thruster::WorldPoint() const {
    return Tako::Mat4x4::Transform(GetOwner()->GetWorldMatrix(), point_);
}
