#!/bin/sh
set -e
rm -rf /tmp/minibox-demo
echo hi > /tmp/minibox-demo-hello.txt
mkdir -p /tmp/minibox-demo
cp /tmp/minibox-demo-hello.txt /tmp/minibox-demo/hello.txt
minibox import demo /tmp/minibox-demo
minibox images