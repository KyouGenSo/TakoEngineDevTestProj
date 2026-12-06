// Script/Rocket.h
#pragma once
#include "Script.h"

namespace Tako {
    class RigidbodyComponent;
}

/// <summary>
/// Rigidbody を、上向きの力で押し続ける。何かに当たると、当たった面から離れる向きへ弾かれる
/// </summary>
TCLASS(Requires = "RigidbodyComponent")
class Rocket : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void FixedTick(float fixedDeltaTime) override;

    void OnCollisionEnter(const Tako::Collision& collision) override;

private: //メンバー変数
    Tako::RigidbodyComponent* body_ = nullptr;
};
