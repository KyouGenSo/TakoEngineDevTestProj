#include "SleepColor.h"
#include "Actor.h"
#include "Input.h"
#include "MeshComponent.h"
#include "Object3d.h"
#include "RigidbodyComponent.h"

void SleepColor::Tick(float) {
    Tako::RigidbodyComponent* body = GetOwner()->GetComponent<Tako::RigidbodyComponent>();
    if (!body) {
        return;
    }
    const Tako::Input* input = Tako::Input::GetInstance();
    if (input->TriggerKey(DIK_Z)) {
        body->Sleep();
    }
    if (input->TriggerKey(DIK_X)) {
        body->WakeUp();
    }

    Tako::MeshComponent* mesh = GetOwner()->GetComponent<Tako::MeshComponent>();
    if (Tako::Object3d* object = mesh ? mesh->GetObject3d() : nullptr) {
        object->SetMaterialColor(body->IsSleeping() ? sleepingColor_ : awakeColor_);
    }
}
