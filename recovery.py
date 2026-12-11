import math

def recommend_recovery(required_units:int,current_cases:int,new_pack_size:int) -> dict:
    projected_units = current_cases * new_pack_size

    shortage = max(0,required_units - projected_units)

    recommended_cases = max(current_cases, math.ceil(required_units /new_pack_size))
    additional_cases = recommended_cases - current_cases
    revised_units = recommended_cases * new_pack_size

    return {
        "required_units": required_units,
        "projected_units": projected_units,
        "shortage": shortage,
        "recommended_cases": recommended_cases,
        "additional_cases": additional_cases,
        "revised_units": revised_units,
        "excess_units": revised_units - required_units
    }
if __name__ == "__main__":
    print("PO-101",recommend_recovery(240,10,18))
    print("PO-102",recommend_recovery(480,20,18))

