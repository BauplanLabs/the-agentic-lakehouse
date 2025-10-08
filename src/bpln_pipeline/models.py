import bauplan


@bauplan.model(materialization_strategy="REPLACE", name='A')
@bauplan.python("3.10")
def join_and_filter(
    trips=bauplan.Model(
        'taxi_fhvhv',
        columns=['pickup_datetime', 'PULocationID', 'trip_miles'],
        filter="WHERE pickup_datetime >= '2022-12-25T00:00:00-05:00' AND pickup_datetime < '2022-12-31T00:00:00-05:00'"
    ),
    zones=bauplan.Model("taxi_zones", columns=["LocationID", "Borough"]),
):
    pickup_location_table = trips.join(
        zones, "PULocationID", "LocationID"
    ).combine_chunks()
    return pickup_location_table


@bauplan.model(materialization_strategy="REPLACE", name='B')
@bauplan.python("3.11", pip={"pandas": "2.0.0"})
def clean_and_transform(data=bauplan.Model("join_and_filter")):
    import pandas as pd
    df = data.to_pandas()
    df = df[df["trip_miles"] > 0.0]
    print(f"Got {len(df)} rows after filtering")
    return df
