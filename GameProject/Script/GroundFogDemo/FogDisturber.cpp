#include "FogDisturber.h"
#include "Actor.h"
#include "GroundFog.h"

#include <algorithm>
#include <cmath>

namespace {
    constexpr float kTeleport  = 3.0f;   // 1 フレームでこれ以上（m）動いたら、置き直しとみなして跡を付けない
    constexpr float kSmoothing = 20.0f;  // 速度をならす速さ（1 秒あたり）
}

void FogDisturber::LateTick(float deltaTime) {
    const Tako::Actor*  owner    = GetOwner();
    const Tako::Vector3 position = owner->GetWorldPosition();
    const Tako::Actor*  fogActor = owner->Resolve(fog_);
    GroundFog*          fog      = fogActor ? fogActor->GetScript<GroundFog>() : nullptr;

    if (fog && hasPrevious_ && deltaTime > 0.0f && position.Distance(previous_) < kTeleport) {
        // 物理で動く物は、位置が変わらないフレームと 2 回分動くフレームがあるので、速度はならして使う
        velocity_ += ((position - previous_) / deltaTime - velocity_) * (1.0f - std::exp(-kSmoothing * deltaTime));
        // 霧の上へ離れるほど弱くなる（下の端が霧の底に届いていれば 1）
        const float depth = std::clamp(1.0f - (position.y - radius_ - fog->GetGroundHeight()) / reach_, 0.0f, 1.0f);
        if (depth > 0.0f) {
            fog->AddSplat({ .from = { previous_.x, previous_.z }, .to = { position.x, position.z }, .radius = radius_,
                            .velocity = { velocity_.x, velocity_.z }, .drag = drag_ * depth, .clear = clear_ * depth });
        }
    } else {
        velocity_ = {};
    }
    previous_    = position;
    hasPrevious_ = true;
}

void FogDisturber::OnActiveChanged(bool) {
    hasPrevious_ = false;
}
