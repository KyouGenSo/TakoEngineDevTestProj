#include "NetworkBall.h"
#include "Actor.h"
#include "NetworkManager.h"
#include "NetworkPlayer.h"
#include "PhysicsWorld.h"
#include "RigidbodyComponent.h"

void NetworkBall::BeginPlay() {
    // 球はサーバーから少し遅れて届くので、撃った人の PC では、歩いて自分の球に追い付いてしまう。どの PC でも、撃った人とは当たらなくする
    if (const Tako::Actor* shooter = GetOwner()->Resolve(shooter_)) {
        Tako::PhysicsWorld::GetInstance()->IgnoreCollision(GetOwner(), shooter, true);
    }
    if (!Tako::NetworkManager::GetInstance()->HasAuthority()) {
        return;
    }
    GetOwner()->GetComponent<Tako::RigidbodyComponent>()->SetLinearVelocity(direction_ * speed_);
    SetTimer(lifeTime_, [this] { GetOwner()->Destroy(); });
}

void NetworkBall::OnCollisionEnter(const Tako::Collision& collision) {
    if (!Tako::NetworkManager::GetInstance()->HasAuthority() || !collision.actor->GetScript<NetworkPlayer>()) {
        return;
    }
    if (const Tako::Actor* shooter = GetOwner()->Resolve(shooter_)) {
        shooter->GetScript<NetworkPlayer>()->AddScore();
    }
}
