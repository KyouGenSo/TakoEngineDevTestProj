#pragma once
#include "ActorRef.h"
#include "Script.h"

#include <cstdint>
#include <vector>

/// <summary>
/// PbrDemo シーンの進行役。1〜3 キーで視点を替え、E キーで自動露出を切り替える
/// </summary>
TCLASS()
class PbrDemoControl : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    /// <summary>
    /// カメラを、視点の Actor の位置と向きへ動かし、太陽を点ける・消す
    /// </summary>
    void ShowView(size_t view);

private: //メンバー変数
    TPROPERTY(Edit, Required, ActorWith = "CameraComponent", Tooltip = "視点を替えるときに動かすカメラ（親の無い Actor）")
    Tako::ActorRef camera_;
    TPROPERTY(Edit, Tooltip = "1〜3 キーの視点。カメラを、この Actor の位置と向きへ動かす")
    std::vector<Tako::ActorRef> viewpoints_;
    TPROPERTY(Edit, ActorWith = "LightComponent", Tooltip = "暗い部屋（3 キーの視点）を見ている間は消す平行光源")
    Tako::ActorRef sun_;
};
