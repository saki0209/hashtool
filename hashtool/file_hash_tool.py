#!/usr/bin/env python3
"""
Simple File Hashing Tool for Data Integrity
Supports MD5, SHA-1, SHA-256, and SHA-512 algorithms
"""

import hashlib
import os
import sys
import argparse
from pathlib import Path

def calculate_file_hash(file_path, algorithm='sha256', chunk_size=8192):
    """
    Calculate the hash of a file using the specified algorithm
    
    Args:
        file_path (str): Path to the file
        algorithm (str): Hash algorithm to use
        chunk_size (int): Size of chunks to read file in
    
    Returns:
        str: Hexadecimal hash string
    """
    try:
        hash_func = getattr(hashlib, algorithm.lower())()
    except AttributeError:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except PermissionError:
        raise PermissionError(f"Permission denied: {file_path}")
    except Exception as e:
        raise Exception(f"Error reading file: {e}")

def save_hash_to_file(hash_value, file_path, algorithm, output_file):
    """
    Save hash to a file for later verification
    """
    try:
        with open(output_file, 'w') as f:
            f.write(f"{algorithm.upper()}:{hash_value}  {file_path}\n")
        return True
    except Exception as e:
        print(f"Error saving hash to file: {e}")
        return False

def verify_file_hash(file_path, expected_hash, algorithm='sha256'):
    """
    Verify a file against an expected hash
    
    Returns:
        tuple: (bool, str) - (is_valid, actual_hash)
    """
    actual_hash = calculate_file_hash(file_path, algorithm)
    return actual_hash.lower() == expected_hash.lower(), actual_hash

def parse_hash_file(hash_file):
    """
    Parse a hash file containing algorithm:hash filename format
    """
    try:
        with open(hash_file, 'r') as f:
            line = f.readline().strip()
            
        if ':' in line:
            # Format: ALGORITHM:HASH  FILENAME
            algorithm_hash, filename = line.split('  ', 1)
            algorithm, hash_value = algorithm_hash.split(':', 1)
            return algorithm.strip().lower(), hash_value.strip(), filename.strip()
        else:
            # Assume it's just a hash value
            return 'sha256', line.strip(), file_path
    except Exception as e:
        raise ValueError(f"Invalid hash file format: {e}")

def main():
    parser = argparse.ArgumentParser(
        description='File Hashing Tool for Data Integrity',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Generate SHA-256 hash of a file
  %(prog)s generate document.pdf
  
  # Generate hash with specific algorithm
  %(prog)s generate -a md5 document.pdf
  
  # Save hash to file
  %(prog)s generate -a sha256 -o document.pdf.sha256 document.pdf
  
  # Verify file against hash
  %(prog)s verify document.pdf -H "abc123..."
  
  # Verify using hash file
  %(prog)s verify document.pdf -f document.pdf.sha256
  
  # Compare two files
  %(prog)s compare file1.txt file2.txt
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Generate subcommand
    generate_parser = subparsers.add_parser('generate', help='Generate file hash')
    generate_parser.add_argument('file', help='File to hash')
    generate_parser.add_argument('-a', '--algorithm', 
                               choices=['md5', 'sha1', 'sha256', 'sha512'],
                               default='sha256',
                               help='Hash algorithm (default: sha256)')
    generate_parser.add_argument('-o', '--output', 
                               help='Output file to save hash')
    
    # Verify subcommand
    verify_parser = subparsers.add_parser('verify', help='Verify file against hash')
    verify_parser.add_argument('file', help='File to verify')
    verify_parser_group = verify_parser.add_mutually_exclusive_group(required=True)
    verify_parser_group.add_argument('-H', '--hash', help='Expected hash value')
    verify_parser_group.add_argument('-f', '--hash-file', help='File containing hash')
    verify_parser.add_argument('-a', '--algorithm', 
                              choices=['md5', 'sha1', 'sha256', 'sha512'],
                              help='Hash algorithm (required if using -H)')
    
    # Compare subcommand
    compare_parser = subparsers.add_parser('compare', help='Compare two files')
    compare_parser.add_argument('file1', help='First file')
    compare_parser.add_argument('file2', help='Second file')
    compare_parser.add_argument('-a', '--algorithm', 
                               choices=['md5', 'sha1', 'sha256', 'sha512'],
                               default='sha256',
                               help='Hash algorithm (default: sha256)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == 'generate':
            file_path = args.file
            
            if not os.path.exists(file_path):
                print(f"Error: File '{file_path}' not found")
                return 1
            
            print(f"Calculating {args.algorithm.upper()} hash for: {file_path}")
            hash_value = calculate_file_hash(file_path, args.algorithm)
            
            print(f"{args.algorithm.upper()}: {hash_value}")
            
            if args.output:
                if save_hash_to_file(hash_value, file_path, args.algorithm, args.output):
                    print(f"Hash saved to: {args.output}")
        
        elif args.command == 'verify':
            file_path = args.file
            
            if not os.path.exists(file_path):
                print(f"Error: File '{file_path}' not found")
                return 1
            
            if args.hash_file:
                if not os.path.exists(args.hash_file):
                    print(f"Error: Hash file '{args.hash_file}' not found")
                    return 1
                
                algorithm, expected_hash, expected_file = parse_hash_file(args.hash_file)
                print(f"Using algorithm: {algorithm.upper()}")
            else:
                if not args.algorithm:
                    print("Error: Algorithm must be specified when using --hash")
                    return 1
                algorithm = args.algorithm
                expected_hash = args.hash
            
            print(f"Verifying: {file_path}")
            is_valid, actual_hash = verify_file_hash(file_path, expected_hash, algorithm)
            
            if is_valid:
                print("✓ SUCCESS: File integrity verified")
                print(f"Hash: {actual_hash}")
            else:
                print("✗ FAILED: File integrity check failed")
                print(f"Expected: {expected_hash}")
                print(f"Actual:   {actual_hash}")
                return 1
        
        elif args.command == 'compare':
            file1, file2 = args.file1, args.file2
            
            for f in [file1, file2]:
                if not os.path.exists(f):
                    print(f"Error: File '{f}' not found")
                    return 1
            
            print(f"Comparing files using {args.algorithm.upper()}:")
            print(f"  File 1: {file1}")
            print(f"  File 2: {file2}")
            
            hash1 = calculate_file_hash(file1, args.algorithm)
            hash2 = calculate_file_hash(file2, args.algorithm)
            
            print(f"\nFile 1 {args.algorithm.upper()}: {hash1}")
            print(f"File 2 {args.algorithm.upper()}: {hash2}")
            
            if hash1 == hash2:
                print("✓ SUCCESS: Files are identical")
            else:
                print("✗ FAILED: Files are different")
                return 1
                
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())