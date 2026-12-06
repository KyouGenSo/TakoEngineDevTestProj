#pragma once
#include "Script.h"
#include "Vector3.h"

namespace Tako {
    class RigidbodyComponent;
}

/// <summary>
/// 同じ Actor の Rigidbody に、選んだ掛け方で力を掛ける。Force 系は毎ステップ、Impulse 系は Interval 秒ごと
/// </summary>
TCLASS(Requires = "RigidbodyComponent")
class Thruster : public Tako::Script {
    GENERATED_BODY()

public: //構造体
    TENUM()
    enum class Mode { Force, Torque, Impulse, ForceAtPosition, ImpulseAtPosition };

public: //メンバー関数
    void BeginPlay() override;

    void FixedTick(float fixedDeltaTime) override;

private: //非公開関数
    /// <summary>
    /// Point（この Actor から見た位置）の、ワールドでの位置
    /// </summary>
    Tako::Vector3 WorldPoint() const;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "力の掛け方")
    Mode                                     mode_     = Mode::Force;
    TPROPERTY(Edit, Tooltip = "掛ける力・回す力・衝撃（ワールドの向き）", Speed = 0.1)
    Tako::Vector3 vector_{ 0.0f, 10.0f, 0.0f };
    TPROPERTY(Edit, Tooltip = "AtPosition で、掛ける位置（この Actor から見た位置）", Speed = 0.05)
    Tako::Vector3                            point_{};
    TPROPERTY(Edit, Tooltip = "Impulse 系で、衝撃を入れる間隔（秒）", ClampMin = 0.1, Speed = 0.1)
    float                                    interval_ = 2.0f;

    Tako::RigidbodyComponent* body_ = nullptr;
};
