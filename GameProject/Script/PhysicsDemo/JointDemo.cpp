#include "JointDemo.h"
#include "Actor.h"
#include "Input.h"
#include "JointComponent.h"
#include "Logger.h"
#include "MeshComponent.h"
#include "Object3d.h"

void JointDemo::BeginPlay() {
    if (motorTorque_ > 0.0f) {
        GetOwner()->GetComponent<Tako::JointComponent>()->SetMotor(motorSpeed_, motorTorque_);
    }
}

void JointDemo::Tick(float) {
    Tako::JointComponent* joint = GetOwner()->GetComponent<Tako::JointComponent>();
    if (!joint) {
        return;
    }
    // SetMotor は、つなぎ直さずに速さだけを変える
    if (motorTorque_ > 0.0f && Tako::Input::GetInstance()->TriggerKey(DIK_M)) {
        motorSpeed_ = -motorSpeed_;
        joint->SetMotor(motorSpeed_, motorTorque_);
    }
    if (joint->IsBroken()) {
        Tako::MeshComponent* mesh = GetOwner()->GetComponent<Tako::MeshComponent>();
        if (Tako::Object3d* object = mesh ? mesh->GetObject3d() : nullptr) {
            object->SetMaterialColor(brokenColor_);
        }
    }
}

void JointDemo::OnJointBreak(float breakForce) {
    Tako::Logger::Log("%s: the joint broke at %.1f N\n", GetOwner()->GetName().c_str(), breakForce);
}
