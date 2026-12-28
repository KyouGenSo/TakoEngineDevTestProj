#include "Flicker.h"
#include "Actor.h"

#include <cmath>

void Flicker::Tick(float deltaTime) {
    time_              = std::fmod(time_ + deltaTime, interval_);
    const float time   = std::fmod(time_ + phase_ * interval_, interval_);
    const bool  isDark = time < blinkSeconds_ * blinks_ && std::fmod(time, blinkSeconds_) < blinkSeconds_ * 0.5f;
    for (Tako::Actor* child : GetOwner()->GetChildren()) {
        child->SetActive(!isDark);
    }
}
