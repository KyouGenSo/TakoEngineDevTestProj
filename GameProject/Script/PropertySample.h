// Script/PropertySample.h
#pragma once
#include "ActorRef.h"
#include "Script.h"
#include "Vector3.h"
#include "Vector4.h"

#include <cstdint>
#include <numbers>
#include <string>
#include <vector>

/// <summary>
/// TPROPERTY の指定子の見本
/// </summary>
TCLASS()
class PropertySample : public Tako::Script {
    GENERATED_BODY()

public: //構造体
    TENUM()
    enum class Mode { Idle, Patrol, Chase };

    TSTRUCT()
    struct Wave {
        GENERATED_STRUCT_BODY()

        TPROPERTY(Edit, ClampMin = 0)
        int32_t count = 3;
        TPROPERTY(Edit, ClampMin = 0, Speed = 0.1)
        float interval = 1.0f;
    };

private: //メンバー変数
    TPROPERTY(Edit)
    bool enabled_ = true;
    TPROPERTY(Edit, ClampMin = 0, ClampMax = 100)
    int32_t hp_ = 100;
    TPROPERTY(Edit, Category = "Move", Tooltip = "1 秒あたりの移動量", ClampMin = 0, Speed = 0.05)
    float speed_ = 3.0f;
    TPROPERTY(Edit, Category = "Move", Angle, Tooltip = "1 秒あたりの回転。欄は度、値はラジアン")
    float turnSpeed_ = std::numbers::pi_v<float>;
    TPROPERTY(Edit, Color)
    Tako::Vector4 tint_ = { 1.0f, 1.0f, 1.0f, 1.0f };
    TPROPERTY(Edit)
    Mode mode_ = Mode::Idle;
    TPROPERTY(Edit)
    Wave wave_;
    TPROPERTY(Edit, Tooltip = "巡回する位置")
    std::vector<Tako::Vector3> waypoints_;
    TPROPERTY(Edit, Asset = "Prefab")
    std::string bulletPrefab_;
    TPROPERTY(Edit, Asset = "Sound")
    std::string hitSound_;
    TPROPERTY(Edit, Required, ActorWith = "ColliderComponent")
    Tako::ActorRef target_;
    TPROPERTY(Visible)
    int32_t killCount_ = 0;
    TPROPERTY(Edit, Transient)
    bool showsDebug_ = false;
    TPROPERTY()
    uint32_t seed_ = 0;

    float timer_ = 0.0f;
};
