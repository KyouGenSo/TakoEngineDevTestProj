#pragma once
#include "ActorRef.h"
#include "Script.h"
#include "Vector2.h"
#include "Vector3.h"

#include <vector>

/// <summary>
/// PixelArtDemo・PixelArtAlley・PixelArtVillage シーンの進行役。WASD と右ドラッグで歩き回り、E・Q キーで上下に動く。1 キーでふつうの描画、2 キーでピクセルアートにする。
/// 3〜5 キーで視点を替え、T キーでカメラを自動でゆっくり横へ往復させる（ドットのちらつきを見るため）
/// </summary>
TCLASS()
class PixelArtDemoControl : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    /// <summary>
    /// カメラを、視点の Actor の位置と向きへ動かす
    /// </summary>
    void ShowView(size_t view);

    void MoveCamera(float deltaTime);

private: //メンバー変数
    TPROPERTY(Edit, Required, ActorWith = "CameraComponent", Tooltip = "動かすカメラ（親の無い Actor）")
    Tako::ActorRef              camera_;
    TPROPERTY(Edit, Required, ActorWith = "PixelArtComponent", Tooltip = "1・2 キーで切り替える Pixel Art の Actor")
    Tako::ActorRef              pixelArt_;
    TPROPERTY(Edit, Tooltip = "左右に動かす木箱（無ければ空のまま）")
    Tako::ActorRef              crate_;
    TPROPERTY(Edit, Tooltip = "3〜5 キーの視点。カメラを、この Actor の位置と向きへ動かす")
    std::vector<Tako::ActorRef> viewpoints_;
    TPROPERTY(Edit, Tooltip = "歩く速さ（m/s）", ClampMin = 0, Speed = 0.1)
    float                       moveSpeed_   = 4.0f;
    TPROPERTY(Edit, Tooltip = "T キーの間、横へ動く速さ（m/s）", ClampMin = 0, Speed = 0.05)
    float                       strafeSpeed_ = 0.4f;

    Tako::Vector2 lastMouse_{};
    Tako::Vector3 crateHome_{};
    float         time_       = 0.0f;
    float         strafeTime_ = 0.0f;
    bool          isStrafing_ = false;
};
