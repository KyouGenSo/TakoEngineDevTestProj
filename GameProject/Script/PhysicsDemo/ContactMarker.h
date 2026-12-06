#pragma once
#include "Script.h"

#include <cstdint>
#include <vector>

/// <summary>
/// 同じ Actor のコライダーが何かに当たり始めた所を、矢印で描く（根元が触れた位置、向きが相手の面の向き、長さがぶつかった強さ）。値は Console にも出す
/// </summary>
TCLASS(Requires = "ColliderComponent")
class ContactMarker : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void OnCollisionEnter(const Tako::Collision& collision) override;

    void Draw() override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "矢印の長さ（ぶつかった強さ 1 N·s あたり）", ClampMin = 0, Speed = 0.01)
    float   lengthPerImpulse_ = 0.25f;
    TPROPERTY(Edit, Tooltip = "残しておく矢印の数", ClampMin = 1)
    int32_t maxHits_          = 4;

    std::vector<Tako::Collision> hits_;  ///< 当たった順。actor は空にして持つ
};
