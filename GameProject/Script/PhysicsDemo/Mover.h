#pragma once
#include "Script.h"
#include "Vector3.h"

/// <summary>
/// Play を始めた位置と、そこから Travel だけ離れた位置の間を往復する。Kinematic の Rigidbody に付けると、上の物を運び、当たった物を押す
/// </summary>
TCLASS()
class Mover : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "往復する先（Play を始めた位置からのずれ）", Speed = 0.05)
    Tako::Vector3 travel_{ 4.0f, 0.0f, 0.0f };
    TPROPERTY(Edit, Tooltip = "1 往復に掛ける秒数", ClampMin = 0.1, Speed = 0.1)
    float                                   period_ = 4.0f;

    Tako::Vector3 start_{};
    float         time_    = 0.0f;
};
