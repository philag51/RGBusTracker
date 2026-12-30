import requests as rq
import os
from flask import Flask, jsonify, render_template, request, url_for
from flask_caching import Cache
from dotenv import load_dotenv
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import urlparse, urljoin
import math
from zoneinfo import ZoneInfo


app = Flask(__name__)

app.config.update(
    CACHE_TYPE="SimpleCache",
    CACHE_DEFAULT_TIMEOUT=300
)

cache = Cache(app)


# Reading Buses route colours

rb_colors = {
    "1": "#000000",
    "2": "#0EBD13",
    "2a": "#0EBD13",
    "3": "#B2991F",
    "4": "#A38142",
    "4a": "#A38142",
    "5": "#007670",
    "6": "#007670",
    "6a": "#007670",
    "9": "#097306",
    "9a": "#097306",
    "9b": "#097306",
    "10": "#d11608",
    "11": "#8c5014",
    "12": "#ff8000",
    "13": "#ff8000",
    "14": "#ff8000",
    "15": "#0095ff",
    "15a": "#0095ff",
    "16": "#0095ff",
    "17": "#3E2B89",
    "18": "#097306",
    "19a": "#ff8000",
    "19b": "#ff8000",
    "19c": "#ff8000",
    "20": "#352f29",
    "21": "#6B1425",
    "22": "#C9097F",
    "23": "#8B429D",
    "24": "#8B429D",
    "25": "#C9097F",
    "25a": "#C9097F",
    "26": "#FFDD00",
    "28": "#02959D",
    "28a": "#02959D",
    "29": "#8B429D",
    "29a": "#8B429D",
    "33": "#0F378A",
    "43": "#1A42AE",
    "50": "#004534",
    "50a": "#004534",
    "300": "#1E3991",
    "500": "#7B0B0B",
    "600": "#004534",
    "650": "#004534",
    "701": "#097306",
    "702": "#097306",
}


# Reading Buses route branding

rb_brands = {
    "1": "images/Reading Buses Route logos/jetblack.png",
    "2": "images/Reading Buses Route logos/lime.png",
    "2a": "images/Reading Buses Route logos/lime.png",
    "3": "images/Reading Buses Route logos/leopard.png",
    "4": "images/Reading Buses Route logos/lion.png",
    "4a": "images/Reading Buses Route logos/lion.png",
    "5": "images/Reading Buses Route logos/emerald.png",
    "6": "images/Reading Buses Route logos/emerald.png",
    "6a": "images/Reading Buses Route logos/emerald.png",
    "9": "images/Reading Buses Route logos/buzz.png",
    "9a": "images/Reading Buses Route logos/buzz.png",
    "9b": "images/Reading Buses Route logos/buzz.png",
    "11": "images/Reading Buses Route logos/bronze.png",
    "13": "images/Reading Buses Route logos/orange.png",
    "14": "images/Reading Buses Route logos/orange.png",
    "15": "images/Reading Buses Route logos/sky blue.png",
    "15a": "images/Reading Buses Route logos/sky blue.png",
    "16": "images/Reading Buses Route logos/sky blue.png",
    "17": "images/Reading Buses Route logos/purple.png",
    "18": "images/Reading Buses Route logos/buzz.png",
    "19a": "images/Reading Buses Route logos/little oranges.png",
    "19b": "images/Reading Buses Route logos/little oranges.png",
    "19c": "images/Reading Buses Route logos/little oranges.png",
    "20": "images/Reading Buses Route logos/white knight.png",
    "21": "images/Reading Buses Route logos/claret.png",
    "22": "images/Reading Buses Route logos/pink.png",
    "23": "images/Reading Buses Route logos/berry.png",
    "24": "images/Reading Buses Route logos/berry.png",
    "25": "images/Reading Buses Route logos/pink.png",
    "25a": "images/Reading Buses Route logos/pink.png",
    "26": "images/Reading Buses Route logos/yellow.png",
    "28": "images/Reading Buses Route logos/aqua.png",
    "28a": "images/Reading Buses Route logos/aqua.png",
    "29": "images/Reading Buses Route logos/little berries.png",
    "29a": "images/Reading Buses Route logos/little berries.png",
    "33": "images/Reading Buses Route logos/royal blue.png",
    "43": "images/Reading Buses Route logos/azure.png",
    "50": "images/Reading Buses Route logos/greenwave.png",
    "50a": "images/Reading Buses Route logos/greenwave.png",
    "300": "images/Reading Buses Route logos/hospital p&r.png",
    "500": "images/Reading Buses Route logos/wt p&r.png",
    "600": "images/Reading Buses Route logos/mereoak p&r.png",
    "650": "images/Reading Buses Route logos/mereoak p&r.png",
    "701": "images/Reading Buses Route logos/london line.png",
    "702": "images/Reading Buses Route logos/london line.png",
}


# Operator names

companies = {
    "RBUS": "Reading Buses",
    "NADS": "Newbury & District",
    "RRAR": "RailAir (First)",
    "CTNY": "Thames Valley Buses",
    "THTR": "Thames Travel",
    "CSLB": "Carousel Buses",
    "FTVA": "RailAir (First)",
}


# Operator logos

oplogos = {
    "RBUS": "images/rb-logo.png",
    "NADS": "images/nds-logo.png",
    "CTNY": "images/tvb-logo.png",
    "THTR": "images/tt-logo.png",
    "CSLB": "images/cslb-logo.png",
    "RRAR": "images/railair-logo.png",
    "FTVA": "images/railair-logo.png",
}


# Thames Valley Buses routes

tv_routes = [
    "127",
    "128",
    "129",
    "703",
    "704"
]


# Thames Valley Buses route branding

tv_brands = {
    # "1": "images/Reading Buses Route logos/tv-maidenhead.png",
    # "1A": "images/Reading Buses Route logos/tv-maidenhead.png",
    # "2": "images/Reading Buses Route logos/tv-slowind.png",
    # "5": "images/Reading Buses Route logos/tv-slowind.png",
    # "6": "images/Reading Buses Route logos/tv-slowind.png",
    # "7": "images/Reading Buses Route logos/tv-maidenhead.png",
    # "16": "images/Reading Buses Route logos/tv-maidenhead.png",
    # "53": "images/Reading Buses Route logos/tv-bracknell.png",
    # "108": "images/Reading Buses Route logos/tv-bracknell.png",
    # "121": "images/Reading Buses Route logos/tv-wokingham.png",
    # "122": "images/Reading Buses Route logos/tv-wokingham.png",
    # "123": "images/Reading Buses Route logos/tv-wokingham.png",
    # "124": "images/Reading Buses Route logos/tv-wokingham.png",
    # "125": "images/Reading Buses Route logos/tv-wokingham.png",
    # "125A": "images/Reading Buses Route logos/tv-wokingham.png",
    # "125B": "images/Reading Buses Route logos/tv-wokingham.png",
    # "127": "images/Reading Buses Route logos/tv-wokingham.png",
    # "128": "images/Reading Buses Route logos/tv-wokingham.png",
    # "129": "images/Reading Buses Route logos/tv-wokingham.png",
    # "150": "images/Reading Buses Route logos/tv-bracknell.png",
    # "151": "images/Reading Buses Route logos/tv-wokingham.png",
    # "151A": "images/Reading Buses Route logos/tv-wokingham.png",
    # "156": "images/Reading Buses Route logos/tv-bracknell.png",
    # "157": "images/Reading Buses Route logos/tv-bracknell.png",
    # "158": "images/Reading Buses Route logos/tv-bracknell.png",
    # "171": "images/Reading Buses Route logos/southbrackcirc.png",
    # "172": "images/Reading Buses Route logos/southbrackcirc.png",
    # "194": "images/Reading Buses Route logos/tv-194.png",
    # "227": "images/Reading Buses Route logos/tv-maidenhead.png",
    # "227A": "images/Reading Buses Route logos/tv-maidenhead.png",
    # "228": "images/Reading Buses Route logos/tv-maidenhead.png",
    "703": "images/Reading Buses Route logos/flightline.png",
    "704": "images/Reading Buses Route logos/flightlines.png",
}


tv_colors = {
     "1": "#7703fc",
     "1A": "#7703fc",
     "2": "#7703fc",
     "5": "#7703fc",
     "6": "#7703fc",
     "7": "#7703fc",
     "16": "#7703fc",
     "53": "#ffcc00",
     "108": "#ffcc00",
     "121": "#e05600",
     "122": "#e05600",
     "123": "#e05600",
     "124": "#e05600",
     "125": "#e05600",
     "125A": "#e05600",
     "125B": "#e05600",
     "127": "#e05600",
     "128": "#e05600",
     "129": "#e05600",
     "150": "#ffcc00",
     "151": "#e05600",
     "151A": "#e05600",
     "156": "#ffcc00",
     "157": "#ffcc00",
     "158": "#ffcc00",
     "171": "#0059ff",
     "172": "#0059ff",
     "194": "#450308",
     "227": "#7703fc",
     "227A": "#7703fc",
     "228": "#7703fc",
     "703": "#097306",
     "704": "#097306",
}


# Newbury & District route branding

nds_brands = {
    "730": "images/Reading Buses Route logos/flightlines.png",
    "731": "images/Reading Buses Route logos/flightlines.png",
}


nds_colors = {
    "730": "#097306",
    "731": "#097306",
}


# Thames Travel routes

tt_routes = [
    "34",
    "X24",
    "X34",
    "X40",
    "NX40"
]


tt_brands = {
    "X40": "images/GA TV Route Logos/river-rapids.png",
    "NX40": "images/GA TV Route Logos/river-rapids.png",
    "fallback": "images/tt-logo.png",
}


tt_colors = {
    "X40": "#65bbfc",
    "NX40": "#65bbfc",
    "fallback": "#0c7d16",
}


# Carousel Buses routes

csl_routes = [
    "112",
    "113",
    "127",
    "850"
]


csl_brands = {
    "850": "images/GA TV Route Logos/riversider_850.png",
    "fallback": "images/cslb-logo.png",
}


csl_colors = {
    "850": "#0089CF",
    "fallback": "#ed1c24",
}


# Reading RailAir routes

ra_routes = [
    "RA1"
]


ra_brands = {
    "RA1": "images/railair-logo new.png",
}


ra_colors = {
    "RA1": "#4479cf",
}


# Fleet operator mapping
#
# RailAir RA1 is listed under RRAR,
# but its vehicles are listed under FTVA on Bus Times.

fleet_operator_map = {
    "RRAR": "FTVA",
}


# Load API tokens from .env

load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
BODS_TOKEN = os.getenv("BODS_TOKEN")


# Main tracker page

@app.get("/")
@app.get("/tracker/", endpoint="tracker")
def home():

    return render_template("rg_tracker.html")


# Fetch and cache bus stops

def get_bus_stops():

    cached = cache.get("tracker_bus_stops_v1")

    if cached is not None:
        return cached

    if not API_TOKEN:
        raise RuntimeError("API_TOKEN is missing")

    response = rq.get(
        "https://reading-opendata.r2p.com/api/v1/busstops",
        params={
            "api_token": API_TOKEN
        },
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Unexpected bus stop API response")

    stops = [
        stop for stop in data
        if isinstance(stop, dict)
    ]

    cache.set(
        "tracker_bus_stops_v1",
        stops,
        timeout=3600
    )

    return stops


# Bus stop search endpoint

@app.get("/stop-search/")
@app.get("/api/stop-search")
def stop_search():

    query = request.args.get(
        "q", ""
    ).strip().lower()

    if not query:
        return jsonify([])

    if not API_TOKEN:

        return jsonify({
            "error": "API_TOKEN is missing"
        }), 503

    try:

        data = get_bus_stops()

    except (rq.RequestException, ValueError):

        return jsonify({
            "error": "Could not fetch bus stops"
        }), 502

    seen = set()

    matches = []

    for stop in data:

        desc = str(
            stop.get("description") or ""
        ).strip()

        if query in desc.lower():

            if desc in seen:
                continue

            seen.add(desc)

            matches.append({

                "description": desc,

                "location_code": stop.get(
                    "location_code"
                )

            })

            if len(matches) >= 50:
                break

    return jsonify(matches)


# Normalise vehicle references

def normalise_vehicle_reference(value):

    return "".join(

        c for c in str(value or "").upper()

        if c.isalnum()

    )


# Retrieve fleet information from Bus Times

def get_fleet_data(operator):

    operator = operator.strip().upper()

    key = f"bustimes_fleet_v4_{operator}"

    cached = cache.get(key)

    if cached is not None:
        return cached

    fleet = {}

    url = "https://bustimes.org/api/vehicles/"

    params = {

        "operator": operator,

        "withdrawn": "false"

    }

    visited = set()

    try:

        while url and url not in visited:

            if (

                urlparse(url).netloc != "bustimes.org"

                or urlparse(url).scheme != "https"

            ):

                raise ValueError(
                    "Unexpected pagination URL"
                )

            visited.add(url)

            response = rq.get(

                url,

                params=params,

                timeout=15

            )

            response.raise_for_status()

            data = response.json()

            for item in data.get("results", []):

                if (

                    item.get("withdrawn")

                    or (item.get("operator") or {}).get("id")
                    != operator

                ):

                    continue

                references = (

                    item.get("fleet_code"),

                    item.get("fleet_number"),

                    item.get("reg")

                )

                for ref in references:

                    if ref is not None and str(ref).strip():

                        fleet[
                            normalise_vehicle_reference(ref)
                        ] = item

            url = (

                urljoin(response.url, data["next"])

                if data.get("next")

                else None

            )

            params = None

        # Cache fleet information for one hour

        cache.set(

            key,

            fleet,

            timeout=3600

        )

        # Keep a backup for 24 hours

        cache.set(

            key + "_backup",

            fleet,

            timeout=86400

        )

    except (

        rq.RequestException,

        ValueError,

        TypeError,

        AttributeError,

        KeyError

    ) as error:

        app.logger.warning(

            "Bus Times fleet API error for %s: %s",

            operator,

            error

        )

        fleet = cache.get(
            key + "_backup"
        ) or {}

        cache.set(

            key,

            fleet,

            timeout=60

        )

    return fleet


# Match BODS vehicle references with fleet data

def match_fleet_vehicle(fleet, operator, *refs):

    operator = normalise_vehicle_reference(
        operator
    )

    for ref in refs:

        value = normalise_vehicle_reference(ref)

        if not value:
            continue

        candidates = [value]

        # Remove operator prefix where applicable

        if value.startswith(operator):

            candidates.append(

                value[len(operator):]

            )

        for candidate in candidates:

            if candidate in fleet:

                return fleet[candidate]

            # Match fleet numbers with leading zeros

            if (

                candidate.isdigit()

                and str(int(candidate)) in fleet

            ):

                return fleet[str(int(candidate))]

    return {}


# Maximum age of vehicle positions in seconds
#
# 300 seconds = 5 minutes

max_vehicle_age = 300


# Check whether a vehicle is still reporting recently

def is_vehicle_recent(recorded_at):

    if not recorded_at:
        return False

    try:

        recorded_time = datetime.fromisoformat(

            recorded_at.replace("Z", "+00:00")

        )

        if recorded_time.tzinfo is None:

            recorded_time = recorded_time.replace(

                tzinfo=timezone.utc

            )

        now = datetime.now(timezone.utc)

        age = (

            now - recorded_time

        ).total_seconds()

        return -30 <= age <= max_vehicle_age

    except (

        ValueError,

        TypeError,

        AttributeError

    ):

        return False


# Live vehicle tracker endpoint

@app.get("/tracker-data/")
@app.get("/api/tracker-data")
def tracker_data():

    if not BODS_TOKEN:

        return jsonify({

            "error": "BODS_TOKEN is missing"

        }), 503


    # Allowed operators and routes
    #
    # None means all routes for that operator.

    allowed = {

        "RBUS": None,

        "THTR": tt_routes,

        "CSLB": csl_routes,

        "CTNY": None,

        "NADS": None,

        "RRAR": ra_routes,

        "FTVA": ra_routes,

    }


    # Operator branding and fallback colours

    branding = {

        "RBUS": (

            rb_brands,

            rb_colors,

            "images/rb-logo-transparent.png",

            "#857e7e"

        ),

        "THTR": (

            tt_brands,

            tt_colors,

            oplogos["THTR"],

            "#0c7d16"

        ),

        "CSLB": (

            csl_brands,

            csl_colors,

            oplogos["CSLB"],

            "#ed1c24"

        ),

        "CTNY": (

            tv_brands,

            tv_colors,

            oplogos["CTNY"],

            "#857e7e"

        ),

        "NADS": (

            nds_brands,

            nds_colors,

            oplogos["NADS"],

            "#0b0b0b"

        ),

        "RRAR": (

            ra_brands,

            ra_colors,

            oplogos["RRAR"],

            "#4479cf"

        ),

        "FTVA": (

            ra_brands,

            ra_colors,

            oplogos["FTVA"],

            "#4479cf"

        ),

    }


    # SIRI XML namespace

    ns = {

        "siri": "http://www.siri.org.uk/siri"

    }


    # Return recently cached vehicle data

    cached = cache.get("tracker_bods_v6")

    if cached is not None:

        return jsonify(cached)


    # Retrieve live vehicle positions from BODS

    try:

        response = rq.get(

            "https://data.bus-data.dft.gov.uk/api/v1/datafeed/",

            params={

                "operatorRef": ",".join(allowed),

                "api_key": BODS_TOKEN

            },

            timeout=10

        )

        response.raise_for_status()

        root = ET.fromstring(response.content)

    except (

        rq.RequestException,

        ET.ParseError

    ):

        return jsonify({

            "error": "Failed to fetch BODS vehicle positions"

        }), 502


    # Retrieve cached bus stop names

    stops = {}

    if API_TOKEN:

        try:

            stops = {

                str(stop["location_code"]):

                    str(stop["description"]).strip()

                for stop in get_bus_stops()

                if (

                    stop.get("location_code")

                    and stop.get("description")

                )

            }

        except (

            rq.RequestException,

            ValueError,

            TypeError,

            KeyError

        ):

            app.logger.warning(

                "Could not load stop names; "

                "using BODS destinations"

            )


    # Store processed vehicles and fleet information

    buses = {}

    fleets = {}


    # Process individual vehicles

    for activity in root.findall(

        ".//siri:VehicleActivity",

        ns

    ):

        journey = activity.find(

            "siri:MonitoredVehicleJourney",

            ns

        )

        if journey is None:
            continue


        # Extract a field from the monitored journey

        def field(name):

            return (

                journey.findtext(

                    "siri:" + name,

                    default="",

                    namespaces=ns

                ) or ""

            ).strip()


        # Retrieve operator code

        operator = field(
            "OperatorRef"
        ).upper()


        # Retrieve route number

        route = (

            field("PublishedLineName")

            or field("LineRef")

        )


        # Filter operators and routes

        if operator not in allowed or not route:

            continue

        if (

            allowed[operator] is not None

            and route.upper() not in {

                r.upper()

                for r in allowed[operator]

            }

        ):

            continue


        # Filter stale vehicle positions

        raw_time = activity.findtext(

            "siri:RecordedAtTime",

            namespaces=ns

        )

        if not is_vehicle_recent(raw_time):

            continue


        # Retrieve vehicle reference

        vehicle_ref = field("VehicleRef")


        # Retrieve unique vehicle ID

        vehicle_id = (

            activity.findtext(

                "siri:Extensions/siri:VehicleJourney/"

                "siri:VehicleUniqueId",

                default="",

                namespaces=ns

            ) or ""

        ).strip()

        vehicle = vehicle_id or vehicle_ref

        if not vehicle:

            continue


        # Extract vehicle coordinates

        try:

            lat = float(

                journey.findtext(

                    "siri:VehicleLocation/siri:Latitude",

                    namespaces=ns

                )

            )

            lon = float(

                journey.findtext(

                    "siri:VehicleLocation/siri:Longitude",

                    namespaces=ns

                )

            )

        except (TypeError, ValueError):

            continue


        # Validate coordinates

        if not (

            math.isfinite(lat)

            and math.isfinite(lon)

            and -90 <= lat <= 90

            and -180 <= lon <= 180

        ):

            continue


        # Get vehicle destination

        dest_ref = field("DestinationRef")

        destination = (

            field("DestinationName")

            or stops.get(dest_ref)

            or "Unknown destination"

        )


        # Clean destination formatting

        destination = destination.replace(

            "__", ", "

        ).replace(

            "_", " "

        ).strip()


        # Apply operator and route branding

        (

            brands,

            colors,

            fallback_brand,

            fallback_color

        ) = branding[operator]


        # Retrieve route logo

        brand = (

            brands.get(route)

            or brands.get(route.lower())

            or brands.get(route.upper())

            or fallback_brand

        )


        # Retrieve route colour

        color = (

            colors.get(route)

            or colors.get(route.lower())

            or colors.get(route.upper())

            or fallback_color

        )


        # Format vehicle position timestamp

        seen = raw_time

        recorded = datetime.min.replace(

            tzinfo=timezone.utc

        )

        if raw_time:

            try:

                recorded = datetime.fromisoformat(

                    raw_time.replace("Z", "+00:00")

                )

                if recorded.tzinfo is None:

                    recorded = recorded.replace(

                        tzinfo=timezone.utc

                    )

                seen = recorded.astimezone(

                    ZoneInfo("Europe/London")

                ).strftime(

                    "%d/%m/%Y %H:%M:%S"

                )

            except ValueError:

                pass


        # Remove duplicate vehicles,
        # retaining the newest position

        key = (

            operator,

            vehicle_ref or vehicle_id

        )

        if (

            key in buses

            and buses[key][0] > recorded

        ):

            continue


        # Retrieve fleet information once per operator
        #
        # RRAR uses the FTVA fleet database.

        fleet_operator = fleet_operator_map.get(

            operator,

            operator

        )

        if fleet_operator not in fleets:

            fleets[fleet_operator] = get_fleet_data(

                fleet_operator

            )


        # Match vehicle against fleet information

        fleet = match_fleet_vehicle(

            fleets[fleet_operator],

            fleet_operator,

            vehicle_ref,

            vehicle_id

        )


        # Try the original operator prefix
        # if the mapped operator lookup failed.

        if not fleet and fleet_operator != operator:

            fleet = match_fleet_vehicle(

                fleets[fleet_operator],

                operator,

                vehicle_ref,

                vehicle_id

            )


        # FIXED: Extract vehicle type information

        vehicle_type = fleet.get("vehicle_type") or {}


        # FIXED: Extract vehicle livery information

        livery = fleet.get("livery") or {}


        # Build vehicle JSON data

        buses[key] = (recorded, {

            "operator": operator,

            "operator_code": operator,

            "operator_name": companies[operator],

            "brand": brand,

            "brand_url": url_for(

                "static",

                filename=brand

            ),

            "color": color,

            "vehicle": vehicle,

            "vehicle_id": vehicle_id or None,

            "vehicle_ref": vehicle_ref or None,


            # Vehicle registration

            "vehicle_reg": fleet.get("reg"),


            # Named vehicle

            "vehicle_name": fleet.get("name") or "",


            # Fleet number

            "fleet_number": (

                fleet.get("fleet_code")

                or fleet.get("fleet_number")

            ),


            # Vehicle model

            "vehicle_model": vehicle_type.get("name"),


            # Double decker status

            "double_decker": vehicle_type.get(
                "double_decker"
            ),


            # Coach status

            "coach": vehicle_type.get("coach"),


            # Fuel type

            "fuel": vehicle_type.get("fuel"),


            # Electric vehicle status

            "electric": vehicle_type.get("electric"),


            # Actual vehicle livery

            "livery_name": livery.get("name"),

            "livery_css": livery.get("left"),

            "livery_left": livery.get("left"),

            "livery_right": livery.get("right"),


            # Onboard vehicle features

            "special_features": fleet.get(
                "special_features"
            ),


            # Route and destination

            "route": route,

            "destination": destination,

            "dest": destination,

            "dest_ref": dest_ref or None,


            # Vehicle coordinates

            "lat": lat,

            "lon": lon,


            # Last recorded position

            "seen": seen,

            "time": seen,

        })


    # Convert vehicle dictionary into a JSON list

    result = [

        item[1]

        for item in buses.values()

    ]


    # Cache live positions for 10 seconds

    cache.set(

        "tracker_bods_v6",

        result,

        timeout=10

    )


    # Return live vehicle data

    return jsonify(result)


# Start the Flask application

# if __name__ == "__main__":

#     app.run()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)