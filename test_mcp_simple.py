#!/usr/bin/env python3
"""
Simple test script for the Crawl4AI MCP Server
Tests basic functionality without external dependencies.
"""

import urllib.request
import urllib.error
import socket


def test_mcp_server():
    """Test the MCP server functionality using standard library only."""

    print("🧪 Testing Crawl4AI MCP Server...")
    print("=" * 50)

    # Test 1: Check if server is running
    print("1. Testing server availability...")
    try:
        # Try to connect to the server
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex(("localhost", 8051))
        sock.close()

        if result == 0:
            print("   ✅ Server is running on port 8051")
        else:
            print("   ❌ Server is not responding on port 8051")
            return False
    except Exception as e:
        print(f"   ❌ Error testing server: {e}")
        return False

    # Test 2: Check Neo4j availability
    print("\n2. Testing Neo4j availability...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex(("localhost", 7474))
        sock.close()

        if result == 0:
            print("   ✅ Neo4j is running on port 7474")
        else:
            print("   ❌ Neo4j is not responding on port 7474")
    except Exception as e:
        print(f"   ❌ Error testing Neo4j: {e}")

    # Test 3: Check Neo4j Bolt port
    print("\n3. Testing Neo4j Bolt port...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex(("localhost", 7687))
        sock.close()

        if result == 0:
            print("   ✅ Neo4j Bolt is running on port 7687")
        else:
            print("   ❌ Neo4j Bolt is not responding on port 7687")
    except Exception as e:
        print(f"   ❌ Error testing Neo4j Bolt: {e}")

    print("\n" + "=" * 50)
    print("🎉 MCP Server Test Complete!")
    print("\n📋 Service Status:")
    print(f"   🤖 MCP Server: http://localhost:8051")
    print(f"   📝 MCP SSE: http://localhost:8051/sse")
    print(f"   📊 Neo4j Browser: http://localhost:7474")
    print(f"   🔌 Neo4j Bolt: bolt://localhost:7687")

    print("\n🔧 Next Steps:")
    print("   1. Connect your MCP client to: http://localhost:8051/sse")
    print("   2. Test crawling: 'crawl_single_page' or 'smart_crawl_url'")
    print("   3. Test RAG: 'perform_rag_query'")
    print("   4. Test knowledge graph: 'parse_github_repository'")

    print("\n💡 To test with a real MCP client:")
    print("   - Claude Desktop: Add to MCP config")
    print(
        '   - Claude Code: claude mcp add-json crawl4ai-rag \'{"type":"sse","url":"http://localhost:8051/sse"}\' --scope user'
    )

    return True


if __name__ == "__main__":
    test_mcp_server()
