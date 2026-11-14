// Script/GlowSample.cpp
#include "GlowSample.h"
#include "Actor.h"
#include "MeshComponent.h"
#include "Object3d.h"

void GlowSample::Tick(float) {
    Tako::MeshComponent* mesh   = GetOwner()->GetComponent<Tako::MeshComponent>();
    Tako::Object3d*      object = mesh ? mesh->GetObject3d() : nullptr;
    if (!object) {
        return;
    }
    // 毎フレーム渡す（Play 中に Inspector で色を変えても、すぐに効く）
    object->SetMaterialColor(glowColor_);
}
