#include "LiftZone.h"
#include "Actor.h"
#include "RigidbodyComponent.h"

// Stay は、中に居る間、物理のステップごとに届く。重力で落ちないよう、上向きの速さを毎回書き換える
void LiftZone::OnCollisionStay(const Tako::Collision& collision) {
    if (Tako::RigidbodyComponent* body = collision.actor->GetComponent<Tako::RigidbodyComponent>()) {
        Tako::Vector3 velocity = body->GetLinearVelocity();
        velocity.y = liftSpeed_;
        body->SetLinearVelocity(velocity);
    }
}
