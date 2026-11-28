#pragma once
#include "ActorRef.h"
#include "Script.h"

#include <string>
#include <vector>

namespace Tako {
    class CharacterControllerComponent;
}

/// <summary>
/// PhysicsDemo シーンの Player の、歩く・跳ぶ（Hero）以外の操作。C でしゃがむ、G で動く床に付いていくかを切り替え、F で壁をすり抜けるかを切り替え、
/// 数字キーで区画へ移る。画面の文字（今の区画の説明、操作、足元の状態）も毎フレーム書く
/// </summary>
TCLASS(Requires = "CharacterControllerComponent")
class DemoPlayer : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

    void OnControllerColliderHit(const Tako::ControllerColliderHit& hit) override;

private: //非公開関数
    /// <summary>
    /// 全長を、立った長さとしゃがんだ長さの間で切り替える。Mesh も、足元を保ったまま同じ長さにする
    /// </summary>
    void ToggleCrouch();

    void UpdateHud();

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "数字キー（1 から順）で移る先の Actor。その位置に立つ")
    std::vector<Tako::ActorRef> stations_;
    TPROPERTY(Edit, Tooltip = "区画ごとの説明（Stations と同じ並び）。一番近い区画の文を、画面の上に出す")
    std::vector<std::string>    notes_;
    TPROPERTY(Edit, Required, ActorWith = "UILayoutComponent", Tooltip = "文字を出す UI Layout の Actor（Note と Status の要素に書く）")
    Tako::ActorRef              hud_;
    TPROPERTY(Edit, Tooltip = "F キーで、Player と当たらなくする・戻す Actor")
    Tako::ActorRef              ghostWall_;
    TPROPERTY(Edit, Tooltip = "しゃがんだときの全長", ClampMin = 0.1, Speed = 0.05)
    float                       crouchHeight_ = 0.9f;

    Tako::CharacterControllerComponent* controller_  = nullptr;
    float                               standHeight_ = 0.0f;
    bool                                isGhost_     = false;
    bool                                isBlocked_   = false;
    std::string                         lastTouched_ = "-";
};
