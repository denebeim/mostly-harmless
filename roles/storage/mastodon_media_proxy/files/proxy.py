#!/usr/bin/env python3
"""Read only public S3 objects from a fixed bucket. No generic signing API."""
import datetime as dt
import hashlib
import hmac
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import urllib.parse
import xml.etree.ElementTree as ET

EMPTY = hashlib.sha256(b"").hexdigest()
PUBLIC = "http://acs.amazonaws.com/groups/global/AllUsers"


def sign(secret, value):
    return hmac.new(secret, value.encode(), hashlib.sha256).digest()


def s3_request(method, path, query="", extra=None):
    now = dt.datetime.now(dt.timezone.utc)
    date, stamp = now.strftime("%Y%m%d"), now.strftime("%Y%m%dT%H%M%SZ")
    scope = f"{date}/{REGION}/s3/aws4_request"
    headers = {"host": ENDPOINT.netloc, "x-amz-content-sha256": EMPTY, "x-amz-date": stamp}
    headers.update(extra or {})
    signed = ";".join(sorted(headers))
    canonical = "\n".join([method, path, query, "".join(f"{k}:{headers[k]}\n" for k in sorted(headers)), signed, EMPTY])
    string = "\n".join(["AWS4-HMAC-SHA256", stamp, scope, hashlib.sha256(canonical.encode()).hexdigest()])
    key = sign(sign(sign(sign(("AWS4" + CREDENTIALS["secret"]).encode(), date), REGION), "s3"), "aws4_request")
    headers["Authorization"] = (f"AWS4-HMAC-SHA256 Credential={CREDENTIALS['access_key']}/{scope},"
                                f" SignedHeaders={signed}, Signature={sign(key, string).hex()}")
    connection = (http.client.HTTPSConnection if ENDPOINT.scheme == "https" else http.client.HTTPConnection)(
        ENDPOINT.hostname, ENDPOINT.port, timeout=20)
    connection.request(method, path + ("?" + query if query else ""), headers=headers)
    return connection, connection.getresponse()


def key_path(request):
    parsed = urllib.parse.urlsplit(request)
    if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
        return None
    segments = urllib.parse.unquote(parsed.path, errors="strict").split("/")[1:]
    if not segments or any(not x or x in (".", "..") or "\\" in x or
                           any(ord(c) < 32 or ord(c) == 127 for c in x) for x in segments):
        return None
    # Mastodon S3_ALIAS_HOST URLs omit the bucket from the path.
    return "/" + BUCKET + "/" + "/".join(urllib.parse.quote(x, safe="-_.~") for x in segments)


def is_public(path):
    conn, response = s3_request("GET", path, "acl=")
    try:
        if response.status != 200:
            return False
        document = ET.fromstring(response.read(65537))
        return any(g.findtext("{*}Grantee/{*}URI") == PUBLIC and
                   g.findtext("{*}Permission") in ("READ", "FULL_CONTROL")
                   for g in document.findall(".//{*}Grant"))
    finally:
        conn.close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Avoid logging object names or bearer-like URL material.
        return

    def handle_read(self):
        if self.client_address[0] != DMZ:
            self.send_error(403)
            return
        try:
            path = key_path(self.path)
            if not path or not is_public(path):
                self.send_error(404)
                return
            extras = {}
            for header in ("Range", "If-None-Match", "If-Modified-Since", "If-Match", "If-Unmodified-Since"):
                if header in self.headers:
                    extras[header.lower()] = self.headers[header].strip()
            conn, response = s3_request(self.command, path, extra=extras)
        except (OSError, ValueError, http.client.HTTPException, ET.ParseError):
            self.send_error(502)
            return
        try:
            if response.status not in (200, 206, 304, 412, 416):
                self.send_error(404 if response.status in (403, 404) else 502)
                return
            self.send_response(response.status)
            for header in ("Content-Type", "Content-Length", "Content-Range", "Content-Disposition", "Accept-Ranges",
                           "ETag", "Last-Modified", "Cache-Control", "Expires"):
                value = response.getheader(header)
                if value is not None:
                    self.send_header(header, value)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if self.command == "GET":
                while chunk := response.read(65536):
                    self.wfile.write(chunk)
        except (OSError, http.client.HTTPException):
            self.close_connection = True
        finally:
            conn.close()

    do_GET = do_HEAD = handle_read

    def deny(self):
        self.send_error(405)

    do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_CONNECT = do_TRACE = deny


if __name__ == "__main__":
    ENDPOINT = urllib.parse.urlsplit(os.environ["S3_ENDPOINT"])
    assert ENDPOINT.scheme in ("http", "https") and not ENDPOINT.path and not ENDPOINT.query and not ENDPOINT.username
    REGION, BUCKET, DMZ = (os.environ[k] for k in ("S3_REGION", "S3_BUCKET", "DMZ_ADDRESS"))
    CREDENTIALS = json.loads((Path(os.environ["CREDENTIALS_DIRECTORY"]) / "s3").read_text())
    ThreadingHTTPServer((os.environ["BIND_ADDRESS"], 8081), Handler).serve_forever()
