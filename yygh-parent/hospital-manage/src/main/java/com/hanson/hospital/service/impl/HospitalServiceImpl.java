package com.hanson.hospital.service.impl;

import com.alibaba.fastjson.JSONObject;
import com.hanson.hospital.mapper.OrderInfoMapper;
import com.hanson.hospital.mapper.ScheduleMapper;
import com.hanson.hospital.model.OrderInfo;
import com.hanson.hospital.model.Patient;
import com.hanson.hospital.model.Schedule;
import com.hanson.hospital.service.HospitalService;
import com.hanson.hospital.util.ResultCodeEnum;
import com.hanson.hospital.util.YyghException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.UpdateWrapper;
import java.util.Date;
import java.util.HashMap;
import java.util.Map;

@Service
@Slf4j
public class HospitalServiceImpl implements HospitalService {

	@Autowired
	private ScheduleMapper hospitalMapper;

    @Autowired
    private OrderInfoMapper orderInfoMapper;

    @Transactional(rollbackFor = Exception.class)
    @Override
    public Map<String, Object> submitOrder(Map<String, Object> paramMap) {
        String hoscode = (String) paramMap.get("hoscode");
        String depcode = (String) paramMap.get("depcode");
        String scheduleId = (String) paramMap.get("hosScheduleId");
        Schedule schedule = this.getSchedule(scheduleId);
        if (schedule == null || !hoscode.equals(schedule.getHoscode()) || !depcode.equals(schedule.getDepcode())
                || new BigDecimal(schedule.getAmount()).compareTo(new BigDecimal((String)paramMap.get("amount"))) != 0
                || !Integer.valueOf(1).equals(schedule.getStatus())) {
            throw new YyghException(ResultCodeEnum.DATA_ERROR);
        }
        int remaining = schedule.getAvailableNumber() - 1;
        if (remaining < 0 || hospitalMapper.update(new Schedule(), new UpdateWrapper<Schedule>()
                .eq("id", schedule.getId()).eq("status", 1).gt("available_number", 0)
                .setSql("available_number = available_number - 1")) != 1) {
            throw new YyghException("号源已约满", 240);
        }
        schedule = hospitalMapper.selectOne(new QueryWrapper<Schedule>().eq("id", schedule.getId()).last("FOR UPDATE"));
        remaining = schedule.getAvailableNumber();
        OrderInfo order = new OrderInfo();
        order.setPatientId(this.savePatient(JSONObject.parseObject(JSONObject.toJSONString(paramMap), Patient.class)));
        order.setScheduleId(schedule.getId());
        Integer lastNumber = orderInfoMapper.maxBookingNumber(schedule.getId());
        order.setNumber((lastNumber == null ? 0 : lastNumber) + 1);
        order.setAmount(new BigDecimal((String)paramMap.get("amount")));
        order.setFetchTime(paramMap.get("reserveDate") + ("0".equals(paramMap.get("reserveTime")) ? " 09:00前" : " 14:00前"));
        order.setFetchAddress("一层演示取号窗口");
        order.setOrderStatus(0);
        orderInfoMapper.insert(order);
        Map<String,Object> result = inventory(schedule);
        result.put("hosRecordId", order.getId());
        result.put("number", order.getNumber());
        result.put("fetchTime", order.getFetchTime());
        result.put("fetchAddress", order.getFetchAddress());
        return result;
    }

    @Override
    public void updatePayStatus(Map<String, Object> paramMap) {
        String hoscode = (String)paramMap.get("hoscode");
        String hosRecordId = (String)paramMap.get("hosRecordId");

        OrderInfo orderInfo = orderInfoMapper.selectById(hosRecordId);
        if(null == orderInfo) {
            throw new YyghException(ResultCodeEnum.DATA_ERROR);
        }
        //已支付
        orderInfo.setOrderStatus(1);
        orderInfo.setPayTime(new Date());
        orderInfoMapper.updateById(orderInfo);
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public Map<String,Object> updateCancelStatus(Map<String, Object> paramMap) {
        OrderInfo order = orderInfoMapper.selectById((String)paramMap.get("hosRecordId"));
        if (order == null) throw new YyghException(ResultCodeEnum.DATA_ERROR);
        Schedule schedule = hospitalMapper.selectById(order.getScheduleId());
        if (schedule == null || !schedule.getHoscode().equals(paramMap.get("hoscode")))
            throw new YyghException(ResultCodeEnum.DATA_ERROR);
        if (Integer.valueOf(-1).equals(order.getOrderStatus())) return inventory(schedule);
        if (orderInfoMapper.update(new OrderInfo(), new UpdateWrapper<OrderInfo>().eq("id", order.getId())
                .in("order_status", 0, 1).set("order_status", -1).set("quit_time", new Date())) == 1) {
            hospitalMapper.update(new Schedule(), new UpdateWrapper<Schedule>().eq("id", schedule.getId())
                    .lt("available_number", schedule.getReservedNumber()).setSql("available_number = available_number + 1"));
            schedule = hospitalMapper.selectOne(new QueryWrapper<Schedule>().eq("id", schedule.getId()).last("FOR UPDATE"));
        }
        return inventory(schedule);
    }

    private Map<String,Object> inventory(Schedule schedule) {
        Map<String,Object> result = new HashMap<>();
        result.put("reservedNumber", schedule.getReservedNumber());
        result.put("availableNumber", schedule.getAvailableNumber());
        return result;
    }

    private Schedule getSchedule(String frontSchId) {
        return hospitalMapper.selectById(frontSchId);
    }

    /**
     * 医院处理就诊人信息
     * @param patient
     */
    private Long savePatient(Patient patient) {
        // 业务：略
        return 1L;
    }


}
