#!/bin/bash
set -e

RPK_BROKERS="redpanda-0:9092"

echo "Creating ASOS Redpanda topics..."

rpk topic create commands \
  --brokers "$RPK_BROKERS" \
  --partitions 4 \
  --topic-config retention.ms=-1

rpk topic create events \
  --brokers "$RPK_BROKERS" \
  --partitions 8 \
  --topic-config retention.ms=-1

rpk topic create telemetry \
  --brokers "$RPK_BROKERS" \
  --partitions 16 \
  --topic-config retention.ms=3600000

rpk topic create alerts \
  --brokers "$RPK_BROKERS" \
  --partitions 1 \
  --topic-config retention.ms=-1

rpk topic create explanations \
  --brokers "$RPK_BROKERS" \
  --partitions 4 \
  --topic-config retention.ms=-1

echo "All topics created successfully."
rpk topic list --brokers "$RPK_BROKERS"
