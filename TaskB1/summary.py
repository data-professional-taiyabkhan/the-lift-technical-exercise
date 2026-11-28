from datetime import datetime, time, timedelta, timezone

def _parse_created_at(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("created_at must be a non-empty timestamp string")

    value = value.strip()
    if "T" not in value and "t" not in value and " " not in value:
        raise ValueError("created_at must include a time")

    if value.endswith("Z"):
        value = value[:-1] + "+00:00"

    parsed = datetime.fromisoformat(value)

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)

def summarise_week(check_ins, reference_date):
    '''The input check_ins is a list of dictionaries, each with the keys 
    child_id (a string), 
    created_at (an ISO 8601 timestamp string) 
    and mood_score (an integer from 1 to 5 inclusive). 
    The input reference_date is a date. 
    Only check-ins falling in the seven days up to and including that date count.'''
    
    required_keys = {"child_id", "created_at", "mood_score"}
    check = {}
    check_ins_cleaned = []
    rejected_records = []
    start_date = datetime.combine(
        reference_date - timedelta(days=6), 
        time.min, 
        tzinfo=timezone.utc
    )
    
    end_date = datetime.combine(
        reference_date, 
        time.max, 
        tzinfo=timezone.utc
    )

    for r in check_ins:
        if not isinstance(r, dict):
            rejected_records.append((r, 'Record is not a dictionary'))
            continue

        missing_keys = required_keys - r.keys()
        if missing_keys:
            rejected_records.append(
                (r, f"Missing keys: {missing_keys}")
            )
            continue

        child_id = r['child_id']
        if not isinstance(child_id, str) or not child_id.strip():
            rejected_records.append((r, 'Invalid child_id'))
            continue

        mood_score = r['mood_score']
        if (
            not isinstance(mood_score, int) 
            or mood_score < 1 
            or mood_score > 5
            or isinstance(mood_score, bool)  
            ):
            rejected_records.append((r, 'Invalid mood_score'))
            continue

        try:
            created_at = _parse_created_at(r['created_at'])
        except ValueError as e:
            rejected_records.append((r, f'Invalid created_at: {e}'))
            continue


        if not (start_date <= created_at <= end_date):
            rejected_records.append((r, 'created_at outside the 7-day window'))
            continue

        check_ins_cleaned.append((created_at, r))
    
    check_ins_cleaned.sort(key=lambda item: item[0])


    '''
    Records that are missing keys, 
    carry a mood score outside 1 to 5, 
    or have a timestamp that cannot be parsed are rejected rather than crashing the function.
    '''
    for i in check_ins_cleaned:
        
        if i[1]['child_id'] not in check:
            check[i[1]['child_id']] = [i[1]['mood_score']]
        else:
            check[i[1]['child_id']].append(i[1]['mood_score'])
    
    results = {}
    '''
    The function returns two things. 
    First, a dictionary keyed by child_id, 
    - where each value gives the number of check-ins in the window, 
    - the mean mood score rounded to one decimal place, and a trend. 
    Second, a list of any records that were rejected, each paired with the reason it was rejected.
    '''
    for key in check:
        results[key] = {}
        results[key]['count'] = len(check[key])
        results[key]['mean'] = round(sum(check[key]) / len(check[key]), 1)
        if len(check[key]) < 3:
            results[key]['insufficient_data'] = True
            results[key]['trend'] = None
        else:
            results[key]['insufficient_data'] = False
            first_half = check[key][:len(check[key]) // 2]
            second_half = check[key][len(check[key]) // 2:]
            if ((sum(first_half) / len(first_half))+0.5) < (sum(second_half) / len(second_half)):
                results[key]['trend'] = 'up'
            elif sum(first_half) / len(first_half) > (0.5 + (sum(second_half) / len(second_half))):
                results[key]['trend'] = 'down'
            else:
                results[key]['trend'] = 'steady'

    return results, rejected_records