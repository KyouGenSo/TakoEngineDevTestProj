#pragma once
#include "Script.h"

/// <summary>
/// 同じ Actor の Trigger の中に居る Rigidbody を、上へ運ぶ（中に居る間、上向きの速さを Lift Speed に保つ）
/// </summary>
TCLASS(Requires = "ColliderComponent")
class LiftZone : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void OnCollisionStay(const Tako::Collision& collision) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "中に居る Rigidbody の、上向きの速さ", Speed = 0.1)
    float liftSpeed_ = 3.0f;
};
