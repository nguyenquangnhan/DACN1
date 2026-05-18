// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DeepfakeRegistry {
    struct Analysis {
        string videoHash;
        string result;
        uint256 timestamp;
    }

    mapping(string => Analysis) public records;

    event AnalysisRecorded(string videoHash, string result);

    function recordAnalysis(string memory _videoHash, string memory _result) public {
        records[_videoHash] = Analysis(_videoHash, _result, block.timestamp);
        emit AnalysisRecorded(_videoHash, _result);
    }
}