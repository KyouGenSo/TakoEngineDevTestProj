#pragma once
#include "Script.h"
#include "Vector2.h"
#include "Vector3.h"
#include "Vector4.h"

#include <cstdint>

namespace Tako {
    class CharacterControllerComponent;
    class NetworkObjectComponent;
}

/// <summary>
/// 物理の 1 ステップ分の操作。持ち主の PC からサーバーへ送る
/// </summary>
TSTRUCT()
struct NetworkPlayerInput {
    GENERATED_STRUCT_BODY()

    TPROPERTY(Edit)
    Tako::Vector2 move{};
    TPROPERTY(Edit)
    bool          jump = false;
};

/// <summary>
/// 次のステップの動きを変える値。サーバーとずれたとき、サーバーの値へ戻される
/// </summary>
TSTRUCT()
struct NetworkPlayerState {
    GENERATED_STRUCT_BODY()

    TPROPERTY(Edit)
    bool    wasJumpPressed = false;
    TPROPERTY(Edit)
    int32_t jumpsLeft = 0;
};

/// <summary>
/// 「撃つ」の RPC の引数
/// </summary>
TSTRUCT()
struct NetworkShot {
    GENERATED_STRUCT_BODY()

    TPROPERTY(Edit)
    Tako::Vector3 direction{};
};

/// <summary>
/// NetworkDemo のプレイヤー。WASD で歩き、Space で跳ぶ（空中でもう 1 回）、E で球を撃ち、Q で全員の画面に合図を出す
/// </summary>
TCLASS(Requires = "NetworkCharacterComponent")
class NetworkPlayer : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

    void OnReplicated() override;

    /// <summary>
    /// サーバー：撃った球が当たった
    /// </summary>
    void AddScore() { ++score_; }

    //=====================================
    //Setter
    //=====================================
    /// <summary>
    /// サーバー：色を決める。全部の PC に届く
    /// </summary>
    void SetColor(const Tako::Vector4& color);

    //=====================================
    //Getter
    //=====================================
    int32_t GetScore() const { return score_; }

private: //非公開関数
    NetworkPlayerInput ReadInput() const;

    void Move(const NetworkPlayerInput& input);

    void Shoot(const NetworkShot& shot);

    void ApplyColor();

private: //メンバー変数
    TPROPERTY(Edit, Speed = 0.1)
    float         speed_ = 6.0f;
    TPROPERTY(Edit, Speed = 0.1)
    float         jumpSpeed_ = 6.0f;
    TPROPERTY(Visible, Replicated)
    Tako::Vector4 color_{ 1.0f, 1.0f, 1.0f, 1.0f };
    TPROPERTY(Visible, Replicated)
    int32_t       score_ = 0;

    Tako::CharacterControllerComponent* controller_ = nullptr;
    Tako::NetworkObjectComponent*       object_     = nullptr;
    NetworkPlayerState                  state_;
    float                               cheerTime_  = 0.0f;  ///< 合図で白く光る残りの秒数
    float                               shotTimer_  = 0.0f;  ///< 自動操作で、次に撃つまでの秒数
};
