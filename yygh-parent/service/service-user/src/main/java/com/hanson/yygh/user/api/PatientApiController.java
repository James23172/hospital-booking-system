package com.hanson.yygh.user.api;

import com.hanson.yygh.common.result.Result;
import com.hanson.yygh.common.util.AuthContextHolder;
import com.hanson.yygh.model.user.Patient;
import com.hanson.yygh.user.service.PatientService;
import io.swagger.annotations.ApiOperation;
import io.swagger.annotations.ApiParam;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import javax.servlet.http.HttpServletRequest;
import com.hanson.yygh.common.exception.YyghException;
import com.hanson.yygh.common.result.ResultCodeEnum;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import java.util.List;

/**
 * @author hanson
 * @date 2024/5/29 2:04
 */
//就诊人管理接口
@RestController
@RequestMapping("/api/user/patient")
public class PatientApiController {

    @Autowired
    private PatientService patientService;

    //获取就诊人列表
    @GetMapping("auth/findAll")
    public Result findAll(HttpServletRequest request) {
        //获取当前登录用户id
        Long userId = AuthContextHolder.getUserId(request);
        List<Patient> list = patientService.findAllUserId(userId);
        return Result.ok(list);
    }

    //添加就诊人
    @PostMapping("auth/save")
    public Result savePatient(@RequestBody Patient patient, HttpServletRequest request) {
        //获取当前登录用户id
        Long userId = AuthContextHolder.getUserId(request);
        patient.setId(null);
        patient.setUserId(userId);
        patientService.save(patient);
        return Result.ok();
    }

    //根据id获取就诊人信息
    @GetMapping("auth/get/{id}")
    public Result getPatient(@PathVariable Long id, HttpServletRequest request) {
        requireOwner(id, request);
        Patient patient = patientService.getPatientId(id);
        return Result.ok(patient);
    }

    //修改就诊人
    @PostMapping("auth/update")
    public Result updatePatient(@RequestBody Patient patient, HttpServletRequest request) {
        Patient existing = requireOwner(patient.getId(), request);
        patient.setUserId(existing.getUserId());patient.setIsDeleted(existing.getIsDeleted());patient.setCreateTime(existing.getCreateTime());
        patientService.update(patient, new QueryWrapper<Patient>().eq("id",patient.getId()).eq("user_id", existing.getUserId()));
        return Result.ok();
    }

    //删除就诊人
    @DeleteMapping("auth/remove/{id}")
    public Result removePatient(@PathVariable Long id, HttpServletRequest request) {
        Patient existing = requireOwner(id, request);
        patientService.remove(new QueryWrapper<Patient>().eq("id", id).eq("user_id", existing.getUserId()));
        return Result.ok();
    }

    private Patient requireOwner(Long id, HttpServletRequest request) {
        Long userId = AuthContextHolder.getUserId(request);
        Patient patient = patientService.getById(id);
        if (userId == null || patient == null || !userId.equals(patient.getUserId()))
            throw new YyghException(ResultCodeEnum.PERMISSION);
        return patient;
    }

    //根据就诊人id获取就诊人信息
    @GetMapping("inner/get/{id}")
    public Patient getPatientOrder(@PathVariable Long id) {
        Patient patient = patientService.getPatientId(id);
        return patient;
    }
}
