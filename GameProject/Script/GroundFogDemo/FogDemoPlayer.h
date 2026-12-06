#pragma once
#include "ActorRef.h"
#include "Script.h"
#include "Vector3.h"

namespace Tako {
    class Actor;
    class CharacterControllerComponent;
}

/// <summary>
/// GroundFogDemo シーンの Player の、歩く・跳ぶ（Hero）以外の操作。J で剣を振り（空中で押すと、着地で地面を叩く）、K で爆弾を置き、R で霧を静止に戻す。
/// 跳ぶ・着地・叩きつけ・爆発のときに、地面の霧（GroundFog）へ湧き出しを足す
/// </summary>
TCLASS(Requires = "CharacterControllerComponent")
class FogDemoPlayer : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //非公開関数
    /// <summary>
    /// center の周りの霧を、seconds 秒の間、外へ押し出す（source が負なら集める）
    /// </summary>
    /// <param name="lift">縁を持ち上げる速さ（1 秒あたり）</param>
    /// <param name="clear">その場で晴らす強さ（1 秒あたり）</param>
    void Burst(const Tako::Vector3& center, float radius, float source, float lift, float seconds, float clear = 0.0f) const;

    /// <summary>
    /// 爆弾の周りの霧と Rigidbody を吹き飛ばし、爆弾を消す
    /// </summary>
    void Explode(Tako::Actor& bomb);

private: //メンバー変数
    TPROPERTY(Edit, Required, Tooltip = "かき乱す霧（GroundFog の付いた Actor）")
    Tako::ActorRef fog_;
    TPROPERTY(Edit, Required, Tooltip = "剣の付け根の Actor（Player の子）。Y の回転を書き換えて振る")
    Tako::ActorRef swordPivot_;
    TPROPERTY(Edit, Required, Tooltip = "爆弾にする Actor（Active はオフにしておく）。1 個を使い回す")
    Tako::ActorRef bomb_;
    TPROPERTY(Edit, Category = "Sword", Angle, Tooltip = "1 回の振りで剣が回る角度")
    float          swingArc_     = 2.8f;
    TPROPERTY(Edit, Category = "Sword", Tooltip = "1 回の振りに掛かる秒数", ClampMin = 0.05, Speed = 0.01)
    float          swingTime_    = 0.22f;
    TPROPERTY(Edit, Category = "Sword", Angle, Tooltip = "歩く向きへ振り向く速さ（1 秒あたり）")
    float          turnSpeed_    = 12.0f;
    TPROPERTY(Edit, Category = "Bomb", Tooltip = "置いてから爆発するまでの秒数", ClampMin = 0.1, Speed = 0.05)
    float          fuse_         = 1.5f;
    TPROPERTY(Edit, Category = "Bomb", Tooltip = "爆発が届く半径（m）", ClampMin = 0.5, Speed = 0.1)
    float          blastRadius_  = 4.5f;
    TPROPERTY(Edit, Category = "Bomb", Tooltip = "爆発が Rigidbody に与える力積", ClampMin = 0, Speed = 0.5)
    float          blastImpulse_ = 40.0f;

    Tako::CharacterControllerComponent* controller_    = nullptr;
    float                               facing_        = 0.0f;     ///< 向いている向き（Y の回転。0 で +Z）
    float                               swingSide_     = 1.0f;     ///< 今の振りの向き（1 か -1）
    float                               swingProgress_ = 1.0f;     ///< 振りの進み（0〜1。1 で振り終わり）
    float                               bombTimer_     = 0.0f;     ///< 爆発までの残りの秒数（0 以下なら爆弾は置かれていない）
    float                               airTime_       = 0.0f;     ///< 地面を離れてからの秒数
    bool                                wantsSlam_     = false;    ///< 次の着地で地面を叩く
};
