#pragma once
#include "ColorFunc.h"
#include "Matrix4x4.h"
#include "Script.h"
#include "Vector3.h"

#include <cstdint>

/// <summary>
/// 物理の問い合わせを毎フレーム行い、結果を線で描く。飛ばす向きは Actor の +Z、重なりを調べる中心は Actor の位置。
/// 当たれば緑（当たった所までの線・止まった形・面の向きの矢印）、当たらなければ灰色
/// </summary>
TCLASS()
class QueryDemo : public Tako::Script {
    GENERATED_BODY()

public: //構造体
    TENUM()
    enum class Query { Raycast, RaycastAll, SphereCast, BoxCast, CapsuleCast, OverlapSphere, OverlapBox, OverlapCapsule };

public: //メンバー関数
    void Draw() override;

private: //非公開関数
    /// <summary>
    /// 問い合わせに使う形（球・箱・カプセル）を、center に描く。レイは何も描かない
    /// </summary>
    void DrawShape(const Tako::Vector3& center, const Tako::Matrix4x4& axes, const Tako::Color& color) const;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "問い合わせの種類")
    Query                                 query_        = Query::Raycast;
    TPROPERTY(Edit, Tooltip = "飛ばす距離", ClampMin = 0, Speed = 0.1)
    float                                 maxDistance_  = 12.0f;
    TPROPERTY(Edit, Tooltip = "球とカプセルの半径", ClampMin = 0, Speed = 0.05)
    float                                 radius_       = 0.5f;
    TPROPERTY(Edit, Tooltip = "カプセルの全長（両端の半球を含む）", ClampMin = 0, Speed = 0.05)
    float                                 height_       = 2.0f;
    TPROPERTY(Edit, Tooltip = "箱の全長", ClampMin = 0, Speed = 0.05)
    Tako::Vector3 size_{ 1.0f, 1.0f, 1.0f };
    TPROPERTY(Edit, Tooltip = "当たる層のビット（ビット n = 層 n）")
    uint32_t                              layerMask_    = 0xffffffff;
    TPROPERTY(Edit, Tooltip = "オフなら、Trigger を素通りする")
    bool                                  hitsTriggers_ = true;
};
