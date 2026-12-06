#pragma once
#include "ActorRef.h"
#include "Script.h"

#include <cstdint>
#include <vector>

/// <summary>
/// ColorDemo シーンの進行役。1〜3 キーで視点（カメラの位置と、タグ View1〜View3 の Actor）を替え、同じ Actor の UI の上の帯に今の設定を出す
/// </summary>
TCLASS()
class ColorDemoControl : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    /// <summary>
    /// カメラを視点の Actor の位置と向きへ動かし、タグがその視点の Actor だけをオンにする
    /// </summary>
    void ShowView(int32_t view);

private: //メンバー変数
    TPROPERTY(Edit, Required, ActorWith = "CameraComponent", Tooltip = "視点を替えるときに動かすカメラ（親の無い Actor）")
    Tako::ActorRef camera_;
    TPROPERTY(Edit, Tooltip = "1〜3 キーの視点。カメラを、この Actor の位置と向きへ動かす")
    std::vector<Tako::ActorRef> viewpoints_;

    int32_t view_ = 0;
};
