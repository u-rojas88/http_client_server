#!/usr/bin/env python3

#Author: Ulises Rojas
#Email: rojasulises@csu.fullerton.edu
#Course: CPSC 449 - Web Back-End Engineering
#Project: HTTP Clients and Servers

import http.server
import socketserver
import sys
import http.client
import json
import urllib.parse


PORT = 8080

##Filters out FOAAS profanity using PurgoMalum
#
# @param http.server.BaseHTTPRequestHandler - base class to handle HTTP requests
#--- 
# @return msg - dict object with filtered text
##
class HTTPHandler(http.server.BaseHTTPRequestHandler):
    ##Make the API calls to FOAAS/PurgoMalum and return filtered text
    # @param path - url endpoint to a FOAAS request
    # @return msg - dict object containing the new filtered message
    def getContent(self, path):
        if path == '/' or path=='/favicon.ico':
            print(f"{path}: Invalid path.")
            return None
        header = {'Accept': 'application/json'} #json request header
        #tcp connection to remote FOAAS server
        foaas_conn = http.client.HTTPSConnection('foaas.com', timeout=10)
        foaas_conn.request("GET",path,headers=header)
        response = foaas_conn.getresponse()
        msg = json.loads(response.read())

        foaas_conn.request("GET",path,headers={'Accept': 'text/html'})
        rip = foaas_conn.getresponse()
        html = rip.read().decode()
        #tcp connection to remote PurgoMalum server
        purgo_conn = http.client.HTTPSConnection('www.purgomalum.com', timeout=10)
        text = urllib.parse.quote(msg["message"])
        purgo_conn.request("GET",'/service/json?text='+text)
        res = purgo_conn.getresponse()
        filtered = json.loads(res.read())
        msg["message"] = filtered["result"]
        return msg
    
    ##Generates FOAAS-lookalike Html
    def do_GET(self):
        path = urllib.parse.quote(self.path) #get url path       
        content = self.getContent(path)
        if content == None:
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        data = (
                f'<!DOCTYPE html> <html> <head>'
                f'<title>FOAAS - {content["message"]} {content["subtitle"]}</title>'
                f'<meta charset="utf-8"> <meta property="og:title" content="{content["message"]} {content["subtitle"]}">'
                f'<meta property="og:description" content="{content["message"]} {content["subtitle"]}"> <meta name="twitter:card" content="summary" />'
                f'<meta name="twitter:site" content="@foaas" /> <meta name="twitter:title" content="FOAAS: Fuck Off As A Service" />'
                f'<meta name="twitter:description" content="{content["message"]} {content["subtitle"]}" /> <meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<link href="//netdna.bootstrapcdn.com/twitter-bootstrap/2.3.2/css/bootstrap-combined.min.css" rel="stylesheet">'
                f'</head> <body style="margin-top:40px;"> <div class="container">'
                f'<div id="view-10">'
                f'<div class="hero-unit">'
                f'<h1>{content["message"]}</h1>'
                f'<p><em>{content["subtitle"]}</em></p> </div> </div>'
                f'<p style="text-align: center">'
                f'<a href="https://foaas.com">foaas.com</a>'
                f'</p> </div> </body> </html>')
        self.wfile.write(data.encode('utf-8'))

##Host server on {localhost}:{Port=8080}
def main():
    with socketserver.TCPServer(("", PORT), HTTPHandler) as httpd:
        print("serving at port", PORT)
        httpd.serve_forever()


if __name__ == '__main__':
    main()
