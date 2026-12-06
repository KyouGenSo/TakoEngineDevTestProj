#include "ZoneColor.h"
#include "Actor.h"
#include "MeshComponent.h"
#include "Object3d.h"

void ZoneColor::OnCollisionEnter(const Tako::Collision&) {
    ++insideCount_;
    ApplyColor();
}

void ZoneColor::OnCollisionExit(const Tako::Collision&) {
    --insideCount_;
    ApplyColor();
}

void ZoneColor::ApplyColor() {
    Tako::MeshComponent* mesh = GetOwner()->GetComponent<Tako::MeshComponent>();
    if (!mesh) {
        return;
    }
    if (Tako::Object3d* object = mesh->GetObject3d()) {
        object->SetMaterialColor(insideCount_ > 0 ? insideColor_ : emptyColor_);
    }
}
