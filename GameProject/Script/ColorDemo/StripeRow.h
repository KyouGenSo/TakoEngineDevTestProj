#pragma once
#include "ColorFunc.h"
#include "Script.h"
#include "Transform.h"

#include <cstdint>
#include <memory>
#include <vector>

namespace Tako {
    class Decal;
    class InstancedObject3d;
}

/// <summary>
/// ColorDemo の値の段。Actor の位置を中心に、scale の x・y を幅と高さにした矩形へ、colors_ の帯を左から並べる。
/// Mesh を使わない描き方（線・デカール・インスタンシング）の色を、Mesh の段と見比べる。Edit 中も描く
/// </summary>
TCLASS()
class StripeRow : public Tako::Script {
    GENERATED_BODY()

public: //構造体
    TENUM()
    enum class Kind { Line, Decal, Instanced };

public: //メンバー関数
    StripeRow();
    ~StripeRow() override;

    void Draw() override;

private: //非公開関数
    void DrawLines(const Tako::Transform& world) const;

    /// <summary>
    /// 帯ごとのデカールを、Actor の z の面へ投影する（作った次のフレームから出る。定数は DecalManager::UpdateAll が書く）
    /// </summary>
    void DrawDecals(const Tako::Transform& world);

    void DrawInstanced(const Tako::Transform& world);

    /// <summary>
    /// 左から index 本目の帯の矩形（中心と大きさ。z は Actor の位置）
    /// </summary>
    Tako::Transform StripeRect(const Tako::Transform& world, size_t index) const;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "帯の描き方")
    Kind kind_ = Kind::Line;
    TPROPERTY(Edit, Tooltip = "左から順の帯の色（画面の値＝sRGB で書く）")
    std::vector<Tako::Color> colors_ = { Tako::Color32(64, 64, 64), Tako::Color32(128, 128, 128), Tako::Color32(192, 192, 192), Tako::Color32(255, 128, 0) };
    TPROPERTY(Edit, ClampMin = 2, Tooltip = "Line で、帯 1 本に引く横線の数（線は 1 px なので、帯の高さの px より多くして隙間を埋める）")
    int32_t linesPerStripe_ = 160;

    std::vector<std::unique_ptr<Tako::Decal>> decals_;
    std::unique_ptr<Tako::InstancedObject3d>  instanced_;
    std::vector<uint32_t>                     instanceIds_;
};
