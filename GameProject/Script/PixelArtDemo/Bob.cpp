#include "Bob.h"
#include "Actor.h"

#include <cmath>
#include <numbers>

void Bob::BeginPlay() {
    home_ = GetOwner()->GetTransform();
}

void Bob::Tick(float deltaTime) {
    time_ += deltaTime;
    const float      wave      = std::sin((time_ / period_ + phase_) * 2.0f * std::numbers::pi_v<float>);
    Tako::Transform& transform = GetOwner()->GetTransform();
    transform.translate        = home_.translate + move_ * wave;
    transform.rotate           = home_.rotate + turn_ * wave;
    transform.scale            = { home_.scale.x * (1.0f + stretch_.x * wave), home_.scale.y * (1.0f + stretch_.y * wave), home_.scale.z * (1.0f + stretch_.z * wave) };
}
