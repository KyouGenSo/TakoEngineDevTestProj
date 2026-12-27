#include "Sway.h"
#include "Actor.h"

#include <cmath>

void Sway::Tick(float deltaTime) {
    time_ += deltaTime;
    GetOwner()->GetTransform().rotate.z = angle_ * std::sin((time_ / period_ + phase_) * 2.0f * std::numbers::pi_v<float>);
}
