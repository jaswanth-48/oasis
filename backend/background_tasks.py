async def generate_all_gates_background(usecase_id: int):
    """Background task: generate all 6 gates for a new use case."""
    from database import SessionLocal
    from models import UseCase, GateData
    from main import generate_gate_data  # import the existing function

    db = SessionLocal()
    try:
        uc = db.query(UseCase).filter(UseCase.id == usecase_id).first()
        if not uc:
            return

        # Generate each gate sequentially (to avoid overloading Ollama)
        for gate_num in range(1, 7):
            data = await generate_gate_data(uc, gate_num)
            if data:
                gate = db.query(GateData).filter(
                    GateData.usecase_id == usecase_id,
                    GateData.gate_num == gate_num
                ).first()
                if gate:
                    gate.data = data
                else:
                    gate = GateData(usecase_id=usecase_id, gate_num=gate_num, data=data, completed=False)
                    db.add(gate)
                db.commit()
            # Small delay to avoid hammering Ollama
            await asyncio.sleep(2)
    except Exception as e:
        print(f"Background generation failed for usecase {usecase_id}: {e}")
    finally:
        db.close()