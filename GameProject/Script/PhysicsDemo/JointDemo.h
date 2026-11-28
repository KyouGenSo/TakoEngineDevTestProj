#pragma once
#include "ColorFunc.h"
#include "Script.h"

/// <summary>
/// 同じ Actor の Joint の様子を見せる。Break Force で外れたら、Mesh を Broken Color にして Console に知らせる。
/// Motor Torque が 0 でなければ、Hinge のモーターを回し、M キーで向きを逆にする
/// </summary>
TCLASS(Requires = "JointComponent")
class JointDemo : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

    void OnJointBreak(float breakForce) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "外れた後の色")
    Tako::Color brokenColor_{ 0.9f, 0.15f, 0.15f, 1.0f };
    TPROPERTY(Edit, Angle, Tooltip = "モーターの速さ（1 秒あたりの角度）。M キーで向きが逆になる")
    float                                              motorSpeed_  = 0.0f;
    TPROPERTY(Edit, Tooltip = "モーターの力の上限（N·m）。0 なら、モーターには触らない", ClampMin = 0, Speed = 0.5)
    float                                              motorTorque_ = 0.0f;
};
