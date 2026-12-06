// Script/Hero.h
#pragma once
#include "Script.h"

namespace Tako {
    class CharacterControllerComponent;
}

/// <summary>
/// Character Controller の付いた Actor を、W / A / S / D で歩かせて、Space で跳ばせる
/// </summary>
TCLASS(Requires = "CharacterControllerComponent")
class Hero : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

    void FixedTick(float fixedDeltaTime) override;

    void OnControllerColliderHit(const Tako::ControllerColliderHit& hit) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "歩く速さ（1 秒あたり）", ClampMin = 0, Speed = 0.1)
    float speed_ = 5.0f;
    TPROPERTY(Edit, Tooltip = "跳ぶときの、上向きの速さ", ClampMin = 0, Speed = 0.1)
    float jumpSpeed_ = 6.0f;

    Tako::CharacterControllerComponent* controller_ = nullptr;
    bool                                wantsJump_  = false;
};
