#include "UvScroll.h"
#include "Actor.h"
#include "MeshComponent.h"
#include "Object3d.h"

#include <cmath>

void UvScroll::Tick(float deltaTime) {
    offset_.x = std::fmod(offset_.x + speed_.x * deltaTime, 1.0f);
    offset_.y = std::fmod(offset_.y + speed_.y * deltaTime, 1.0f);
    if (Tako::MeshComponent* mesh = GetOwner()->GetComponent<Tako::MeshComponent>()) {
        mesh->GetObject3d()->SetUvTransform(Tako::Transform{ { tiling_.x, tiling_.y, 1.0f }, {}, { offset_.x, offset_.y, 0.0f } });
    }
}
