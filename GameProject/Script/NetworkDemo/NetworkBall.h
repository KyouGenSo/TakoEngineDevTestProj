#pragma once
#include "ActorRef.h"
#include "Script.h"
#include "Vector3.h"

/// <summary>
/// NetworkPlayer が撃つ球。サーバーだけが動かし、当たると撃った人の点が増え、時間が経つと消える
/// </summary>
TCLASS(Requires = "RigidbodyComponent")
class NetworkBall : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void OnCollisionEnter(const Tako::Collision& collision) override;

    /// <summary>
    /// 作ったサーバーが、BeginPlay の前に呼ぶ
    /// </summary>
    void Launch(Tako::ActorId shooter, const Tako::Vector3& direction)
    {
        shooter_.id = shooter;
        direction_  = direction;
    }

private: //メンバー変数
    TPROPERTY(Edit, Speed = 0.1)
    float          speed_ = 12.0f;
    TPROPERTY(Edit, Tooltip = "消えるまでの秒数", Speed = 0.1)
    float          lifeTime_ = 3.0f;
    TPROPERTY(Visible, Replicated)
    Tako::ActorRef shooter_;

    Tako::Vector3 direction_{};
};
