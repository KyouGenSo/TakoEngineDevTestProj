#pragma once
#include "ColorFunc.h"
#include "Script.h"

#include <cstdint>

/// <summary>
/// 同じ Actor の Trigger に何かが入っている間、Mesh の色を変える
/// </summary>
TCLASS(Requires = "ColliderComponent")
class ZoneColor : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void OnCollisionEnter(const Tako::Collision& collision) override;

    void OnCollisionExit(const Tako::Collision& collision) override;

private: //非公開関数
    void ApplyColor();

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "何かが入っている間の色")
    Tako::Color insideColor_{ 1.0f, 0.5f, 0.1f, 1.0f };
    TPROPERTY(Edit, Tooltip = "何も入っていないときの色")
    Tako::Color emptyColor_{ 0.2f, 0.6f, 1.0f, 1.0f };

    int32_t insideCount_ = 0;
};
